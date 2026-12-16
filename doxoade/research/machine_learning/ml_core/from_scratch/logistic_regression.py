# doxoade/research/machine_learning/ml_core/from_scratch/logistic_regression.py
"""
Logistic Regression implementado do zero.
Objetivo: Classificação binária linear com gradiente descendente.
Origem: Implementação própria inspirada em ML-From-Scratch e numpy-ml (MIT License)
Separação de Concerns: Lógica matemática pura, sem CLI ou I/O.
"""
import numpy as np
from typing import Optional, Tuple

# ==========================================
# FUNÇÕES AUXILIARES (com estabilidade numérica)
# ==========================================

def sigmoid(x: np.ndarray) -> np.ndarray:
    """Sigmoid com proteção contra overflow."""
    x = np.clip(x, -500, 500)
    return 1.0 / (1.0 + np.exp(-x))

def cross_entropy_loss(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Binary Cross-Entropy Loss com proteção contra log(0)."""
    eps = 1e-15
    y_pred = np.clip(y_pred, eps, 1 - eps)
    return -np.mean(y_true * np.log(y_pred) + (1 - y_true) * np.log(1 - y_pred))

# ==========================================
# LOGISTIC REGRESSION
# ==========================================

class LogisticRegression:
    """Regressão Logística para classificação binária."""
    
    def __init__(self, learning_rate: float = 0.01, n_iterations: int = 1000, 
                 tol: float = 1e-6, fit_intercept: bool = True, 
                 random_state: Optional[int] = None):
        """
        Inicializa a Regressão Logística.
        
        Args:
            learning_rate: Taxa de aprendizado para gradiente descendente
            n_iterations: Número máximo de iterações
            tol: Tolerância para convergência (diferença mínima de loss)
            fit_intercept: Se deve ajustar o intercepto (bias)
            random_state: Semente para reprodutibilidade
        """
        if learning_rate <= 0:
            raise ValueError(f"learning_rate deve ser > 0, recebido: {learning_rate}")
        if n_iterations < 1:
            raise ValueError(f"n_iterations deve ser >= 1, recebido: {n_iterations}")
        
        self.learning_rate = learning_rate
        self.n_iterations = n_iterations
        self.tol = tol
        self.fit_intercept = fit_intercept
        self.random_state = random_state
        
        # Parâmetros aprendidos
        self.weights = None
        self.bias = None
        self.loss_history = []
        self.n_features = None
    
    def fit(self, X: np.ndarray, y: np.ndarray, verbose: bool = False) -> 'LogisticRegression':
        """
        Ajusta o modelo aos dados.
        
        Args:
            X: Features de treino (n_samples, n_features)
            y: Labels binários (n_samples,) - valores 0 ou 1
            verbose: Se deve imprimir loss a cada 100 iterações
        
        Returns:
            self
        """
        X = np.array(X, dtype=float)
        y = np.array(y, dtype=float).flatten()
        
        # Validação
        if X.shape[0] != y.shape[0]:
            raise ValueError(f"X e y devem ter mesmo n_samples: {X.shape[0]} vs {y.shape[0]}")
        
        unique_classes = np.unique(y)
        if not np.array_equal(unique_classes, [0, 1]):
            raise ValueError(f"y deve conter apenas 0 e 1, encontrado: {unique_classes}")
        
        n_samples, n_features = X.shape
        self.n_features = n_features
        
        # Inicialização de pesos (zeros para convexidade)
        if self.random_state is not None:
            np.random.seed(self.random_state)
        
        self.weights = np.zeros(n_features)
        self.bias = 0.0
        self.loss_history = []
        
        prev_loss = float('inf')
        
        # Gradiente descendente batch
        for i in range(self.n_iterations):
            # Forward pass
            z = np.dot(X, self.weights) + self.bias
            y_pred = sigmoid(z)
            
            # Calcular loss
            loss = cross_entropy_loss(y, y_pred)
            self.loss_history.append(loss)
            
            # Verificar convergência
            if abs(prev_loss - loss) < self.tol and i > 10:
                if verbose:
                    print(f"[INFO] Convergiu na iteração {i} (loss: {loss:.6f})")
                break
            prev_loss = loss
            
            # Backward pass (gradientes)
            error = y_pred - y
            grad_w = np.dot(X.T, error) / n_samples
            grad_b = np.mean(error) if self.fit_intercept else 0.0
            
            # Atualização de pesos
            self.weights -= self.learning_rate * grad_w
            self.bias -= self.learning_rate * grad_b
            
            if verbose and i % 100 == 0:
                print(f"Iteration {i}/{self.n_iterations} - loss: {loss:.6f}")
        
        return self
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Prediz probabilidades para a classe 1.
        
        Args:
            X: Features (n_samples, n_features)
        
        Returns:
            Probabilidades (n_samples,)
        """
        if self.weights is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        X = np.array(X, dtype=float)
        z = np.dot(X, self.weights) + self.bias
        return sigmoid(z)
    
    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        """
        Prediz classes binárias.
        
        Args:
            X: Features (n_samples, n_features)
            threshold: Threshold de decisão (padrão: 0.5)
        
        Returns:
            Classes preditas (n_samples,) - valores 0 ou 1
        """
        probas = self.predict_proba(X)
        return (probas >= threshold).astype(int)
    
    def accuracy(self, X: np.ndarray, y: np.ndarray) -> float:
        """Calcula acurácia do modelo."""
        predictions = self.predict(X)
        return np.mean(predictions == y)
    
    def coefficients(self) -> dict:
        """
        Retorna os coeficientes aprendidos (interpretabilidade).
        
        Returns:
            Dict com 'weights' e 'bias'
        """
        if self.weights is None:
            raise ValueError("Modelo não foi treinado. Chame fit() primeiro.")
        
        return {
            'weights': self.weights.copy(),
            'bias': self.bias,
            'n_features': self.n_features
        }
    
    def decision_boundary(self, X_range: Tuple[float, float], n_points: int = 100) -> np.ndarray:
        """
        Calcula a fronteira de decisão (para 2D).
        Útil para visualização.
        
        Args:
            X_range: (x_min, x_max) para o eixo x
            n_points: Número de pontos na grade
        
        Returns:
            Array com pontos da fronteira (n_points, 2)
        """
        if self.n_features != 2:
            raise ValueError("decision_boundary só funciona para 2 features")
        
        if self.weights[1] == 0:
            raise ValueError("Peso da feature 1 é zero, fronteira indefinida")
        
        x_values = np.linspace(X_range[0], X_range[1], n_points)
        # w0*x0 + w1*x1 + b = 0 => x1 = -(w0*x0 + b) / w1
        y_values = -(self.weights[0] * x_values + self.bias) / self.weights[1]
        
        return np.column_stack([x_values, y_values])

# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do LogisticRegression...")
    
    # ==========================================
    # TESTE 1: Classificação linear simples
    # ==========================================
    print("\n[TESTE 1] Classificação linear (2 classes gaussianas)")
    try:
        np.random.seed(42)
        
        # Classe 0: centrada em (-2, -2)
        X0 = np.random.randn(50, 2) + np.array([-2, -2])
        y0 = np.zeros(50)
        
        # Classe 1: centrada em (2, 2)
        X1 = np.random.randn(50, 2) + np.array([2, 2])
        y1 = np.ones(50)
        
        X_train = np.vstack([X0, X1])
        y_train = np.concatenate([y0, y1])
        
        # Treinar
        model = LogisticRegression(learning_rate=0.1, n_iterations=1000, random_state=42)
        model.fit(X_train, y_train)
        
        # Avaliar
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
    
    # ==========================================
    # TESTE 2: Validação de parâmetros
    # ==========================================
    print("\n[TESTE 2] Validação de parâmetros")
    try:
        # Testar learning_rate inválido
        try:
            LogisticRegression(learning_rate=-0.1)
            print("[FALHA] Teste 2: Deveria lançar ValueError para lr negativo")
        except ValueError:
            pass
        
        # Testar y com classes erradas
        try:
            model = LogisticRegression()
            model.fit(np.array([[1], [2]]), np.array([0, 2]))
            print("[FALHA] Teste 2: Deveria lançar ValueError para y com classe 2")
        except ValueError:
            pass
        
        print("[OK] Teste 2 passou (validações funcionando)")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
    
    # ==========================================
    # TESTE 3: Predict_proba
    # ==========================================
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
