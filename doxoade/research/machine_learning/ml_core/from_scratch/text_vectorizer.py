# doxoade/research/machine_learning/ml_core/from_scratch/text_vectorizer.py
"""
TF-IDF Vectorizer implementado do zero.
Objetivo: Vetorização de texto para similaridade semântica sem dependências externas.
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
import re
from collections import Counter
from typing import List, Dict

class TfidfVectorizer:
    """Vetorizador TF-IDF puro em NumPy."""
    
    def __init__(self, max_features: int = 1000):
        self.max_features = max_features
        self.vocabulary: Dict[str, int] = {}
        self.idf: np.ndarray = None
        self.is_fitted = False
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenização simples: minúsculas e apenas palavras alfanuméricas."""
        text = text.lower()
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def fit(self, corpus: List[str]) -> 'TfidfVectorizer':
        """Aprende o vocabulário e calcula os pesos IDF."""
        # 1. Contar frequência de documentos por termo (DF)
        doc_freq = Counter()
        all_tokens = []
        
        for doc in corpus:
            tokens = set(self._tokenize(doc)) # Set para contar 1x por documento
            doc_freq.update(tokens)
            all_tokens.extend(self._tokenize(doc))
        
        # 2. Selecionar top max_features por frequência
        most_common = doc_freq.most_common(self.max_features)
        self.vocabulary = {word: idx for idx, (word, _) in enumerate(most_common)}
        
        # 3. Calcular IDF: log(N / (1 + DF))
        n_docs = len(corpus)
        self.idf = np.zeros(len(self.vocabulary))
        for word, idx in self.vocabulary.items():
            df = doc_freq[word]
            self.idf[idx] = np.log(n_docs / (1 + df))
        
        self.is_fitted = True
        return self
    
    def transform(self, corpus: List[str]) -> np.ndarray:
        """Transforma uma lista de documentos em matriz TF-IDF esparsa (densa para simplicidade)."""
        if not self.is_fitted:
            raise ValueError("Vectorizer não foi treinado. Chame fit() primeiro.")
        
        n_docs = len(corpus)
        n_features = len(self.vocabulary)
        tfidf_matrix = np.zeros((n_docs, n_features))
        
        for i, doc in enumerate(corpus):
            tokens = self._tokenize(doc)
            if not tokens:
                continue
            
            # TF: frequência do termo no documento / total de termos no documento
            term_counts = Counter(tokens)
            total_terms = len(tokens)
            
            for term, count in term_counts.items():
                if term in self.vocabulary:
                    idx = self.vocabulary[term]
                    tf = count / total_terms
                    tfidf_matrix[i, idx] = tf * self.idf[idx]
            
            # Normalização L2 (crucial para similaridade de cosseno)
            norm = np.linalg.norm(tfidf_matrix[i])
            if norm > 0:
                tfidf_matrix[i] /= norm
                
        return tfidf_matrix
    
    def fit_transform(self, corpus: List[str]) -> np.ndarray:
        """Ajusta e transforma."""
        self.fit(corpus)
        return self.transform(corpus)

def cosine_similarity_matrix(X: np.ndarray, query_vec: np.ndarray) -> np.ndarray:
    """
    Calcula similaridade de cosseno entre uma query e uma matriz de documentos.
    Como os vetores já estão normalizados L2 no transform(), basta o produto escalar.
    """
    # X: (n_docs, n_features), query_vec: (n_features,)
    # Resultado: (n_docs,) com scores de similaridade [0, 1]
    return np.dot(X, query_vec)
