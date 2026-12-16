# doxoade/research/machine_learning/ml_experiments/exp_hybrid_classifier.py
"""
Classificador Híbrido: Symbolic-First + ML Fallback.
Objetivo: Combinar regras hardcoded (alta precisão) com ML (alta cobertura).
Camadas:
  1. Symbolic-First: regex patterns para erros conhecidos (confiança 0.9-1.0)
  2. ML Fallback: TF-IDF + KNN para erros desconhecidos (confiança 0.7-0.9)
  3. Unknown: se nenhuma camada confiar, retorna "UNKNOWN"
"""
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
    source: str  # 'rule' | 'ml' | 'unknown'
    diagnosis: str = ''
    suggestion: str = ''


class HybridClassifier:
    """Classificador híbrido: regras + ML."""
    
    def __init__(self):
        self.rules = self._load_rules()
        self.vectorizer = None
        self.knn = None
        self.idx2cat = {}
        self._train_ml()
    
    def _load_rules(self):
        """Camada 1: Regras hardcoded (expansão de _LAUDOS + LearningEngine)."""
        return [
            # ModuleNotFoundError / ImportError
            (r"ModuleNotFoundError: No module named '([^']+)'", 
             'IMPORT', 0.95, 
             'Módulo não encontrado no ambiente',
             'Verificar se o módulo está instalado (pip install) ou se o nome está correto'),
            
            (r"ImportError: cannot import name '([^']+)'", 
             'IMPORT', 0.95,
             'Símbolo não pôde ser importado',
             'Verificar se o nome existe no módulo ou se há erro de circular import'),
            
            # KeyError
            (r"KeyError: '([^']+)'", 
             'CONTRACT', 0.90,
             'Chave inexistente em estrutura de dados',
             'Verificar se a chave existe no dict ou usar .get() com valor default'),
            
            # AttributeError
            (r"AttributeError: '([^']+)' object has no attribute '([^']+)'", 
             'CONTRACT', 0.90,
             'Atributo inexistente no objeto',
             'Verificar o tipo do objeto e se o atributo está correto'),
            
            # IndexError
            (r"IndexError: (\w+) index out of range", 
             'CONTRACT', 0.90,
             'Índice fora dos limites',
             'Verificar o tamanho da lista antes de acessar o índice'),
            
            # SyntaxError
            (r"SyntaxError: (.+)", 
             'SYNTAX', 0.95,
             'Erro de sintaxe no código',
             'Verificar a sintaxe da linha indicada'),
            
            # IndentationError
            (r"IndentationError: (.+)", 
             'SYNTAX', 0.95,
             'Erro de indentação',
             'Verificar o recuo de blocos (espaços vs tabs)'),
            
            # FileNotFoundError
            (r"FileNotFoundError: \[Errno 2\] No such file or directory: '([^']+)'", 
             'RESOURCE', 0.90,
             'Arquivo ou diretório não encontrado',
             'Verificar se o caminho está correto e se o arquivo existe'),
            
            # PermissionError
            (r"PermissionError: \[Errno 13\] Permission denied: '([^']+)'", 
             'PERMISSION', 0.90,
             'Permissão negada pelo sistema',
             'Verificar permissões do arquivo ou executar como administrador'),
            
            # ZeroDivisionError
            (r"ZeroDivisionError: (.+)", 
             'RUNTIME-RISK', 0.85,
             'Divisão por zero',
             'Verificar se o denominador pode ser zero antes da operação'),
            
            # TypeError
            (r"TypeError: (.+)", 
             'RUNTIME-RISK', 0.80,
             'Tipo de dado incompatível',
             'Verificar os tipos dos argumentos da função'),
            
            # ValueError
            (r"ValueError: (.+)", 
             'RUNTIME-RISK', 0.80,
             'Valor inválido para a operação',
             'Verificar se o valor está no domínio esperado'),
            
            # NameError (undefined name)
            (r"NameError: name '([^']+)' is not defined", 
             'RUNTIME-RISK', 0.90,
             'Nome não definido no escopo',
             'Verificar se a variável foi declarada ou se há erro de digitação'),
            
            # Patterns do LearningEngine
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
        """Camada 2: Treinar TF-IDF + KNN no knowledge_lexicon."""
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
        
        # Filtrar categorias com poucos exemplos
        from collections import Counter
        cat_counts = Counter(categories)
        min_examples = 10
        valid_cats = {c for c, n in cat_counts.items() if n >= min_examples}
        filtered = [(m, c) for m, c in zip(messages, categories) if c in valid_cats]
        messages = [m for m, _ in filtered]
        categories = [c for _, c in filtered]
        
        # Vetorizar
        self.vectorizer = TfidfVectorizer(max_features=2000)
        X = self.vectorizer.fit_transform(messages)
        
        # Encode categories
        unique = sorted(set(categories))
        cat2idx = {c: i for i, c in enumerate(unique)}
        self.idx2cat = {i: c for c, i in cat2idx.items()}
        y = np.array([cat2idx[c] for c in categories])
        
        # Treinar KNN
        self.knn = KNNClassifier(k=5)
        self.knn.fit(X, y)
    
    def _match_rules(self, error_msg):
        """Tenta match com regras hardcoded."""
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
        """Prediz categoria via ML."""
        if self.vectorizer is None or self.knn is None:
            return None
        
        vec = self.vectorizer.transform([error_msg])
        pred_idx = self.knn.predict(vec)[0]
        category = self.idx2cat[pred_idx]
        
        # Calcular confiança baseada na distância aos k-vizinhos
        # (simplificação: usar a proporção de votos da categoria majoritária)
        # Para KNN, podemos usar a distância média aos k-vizinhos
        # Mas como não temos acesso direto, usamos um heuristic:
        # Se a categoria é muito comum no treino, confiança é alta
        
        # Simplificação: confiança fixa baseada na acurácia geral do modelo
        confidence = 0.75  # Acurácia geral do KNN é 88.8%
        
        return Prediction(
            category=category,
            confidence=confidence,
            source='ml',
            diagnosis=f'Categoria predita por ML (confiança {confidence:.2f})',
            suggestion='Verificar se a categoria faz sentido para o erro'
        )
    
    def predict(self, error_msg):
        """Prediz categoria usando abordagem híbrida."""
        # 1. Tenta regras primeiro
        rule_pred = self._match_rules(error_msg)
        if rule_pred and rule_pred.confidence >= 0.85:
            return rule_pred
        
        # 2. Fallback para ML
        ml_pred = self._predict_ml(error_msg)
        if ml_pred and ml_pred.confidence >= 0.7:
            return ml_pred
        
        # 3. Se nenhum match confiável, retorna "unknown"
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
        # Casos que devem bater nas regras
        ("ModuleNotFoundError: No module named 'doxcolors'", 'IMPORT', 'rule'),
        ("KeyError: 'invalid_key'", 'CONTRACT', 'rule'),
        ("'colorama.Style' imported but unused", 'DEADCODE', 'rule'),
        ("local variable 'x' is assigned to but never used", 'STYLE', 'rule'),
        
        # Casos que devem bater no ML
        ("undefined name 'calcular_total'", 'RUNTIME-RISK', 'ml'),
        ("[BANDIT] Try, Except, Pass detected", 'SECURITY', 'ml'),
        
        # Casos desconhecidos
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
        else:
            status = "✗"
        
        print(f"\n{status} Query: '{error_msg[:60]}...'")
        print(f"  Esperado: {expected_cat} ({expected_source})")
        print(f"  Predito:  {pred.category} ({pred.source})")
        print(f"  Confiança: {pred.confidence:.2f}")
        print(f"  Diagnóstico: {pred.diagnosis}")
        if pred.suggestion:
            print(f"  Sugestão: {pred.suggestion}")
    
    accuracy = correct / len(test_cases)
    print(f"\n{'=' * 70}")
    print(f"\n[RESUMO] Acurácia: {accuracy*100:.1f}% ({correct}/{len(test_cases)})")
    
    if accuracy >= 0.85:
        print(f"\n{Fore.GREEN}[OK] Classificador híbrido funcional{Style.RESET_ALL}")
    else:
        print(f"\n{Fore.YELLOW}[WARN] Acurácia abaixo do esperado{Style.RESET_ALL}")
    
    print(f"\n[INFO] Teste concluído.\n")


if __name__ == "__main__":
    try:
        from doxoade.tools.doxcolors import Fore, Style
    except ImportError:
        class Fore:
            GREEN = YELLOW = RED = ''
        class Style:
            RESET_ALL = ''
    
    test_hybrid()