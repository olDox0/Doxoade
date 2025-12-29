# doxoade/neural/logic.py

"""
Neuro-Symbolic Logic Monitor v19.0 (Strict Args).
"""

class ArquitetoLogico:
    def __init__(self):
        self.memoria_variaveis = set()
        self.pilha_parenteses = 0 
        self.estado = "INICIO" 
        self.ultimo_token = ""
        self.assinatura_concluida = False
        
        self.pontuacao = ["(", ")", ":", ",", "."]
        self.keywords = ["def", "return", "if", "else", "with", "open", "as", "pass", "import"]
        
    def reset(self):
        self.__init__()

    def observar(self, token):
        token = token.strip()
        if not token: return
        
        # Atualiza estado baseado em keywords
        if token == "def": 
            self.estado = "NOME"
            self.assinatura_concluida = False
        
        # Processa caracteres estruturais
        for char in token:
            if char == "(": 
                self.pilha_parenteses += 1
                if self.estado in ["NOME", "ARGS_PRE"]: self.estado = "ARGS"
            elif char == ")": 
                if self.pilha_parenteses > 0: self.pilha_parenteses -= 1
                if self.pilha_parenteses == 0 and self.estado == "ARGS": 
                    self.estado = "TRANSICAO" 
            elif char == ":": 
                if self.estado == "TRANSICAO": 
                    self.estado = "CORPO"
                    self.assinatura_concluida = True

        self.ultimo_token = token

    def validar(self, token):
        token = token.strip()
        if not token: return True, "Espaço"

        # 1. Proteção de NOME
        if self.estado == "NOME":
            # Aceita identificador ou '(' colado
            if not token.isidentifier() and "(" not in token:
                return False, "Nome inválido"
            if any(c in ":.," for c in token):
                return False, "Pontuação no nome"

        # 2. Proteção de ARGS (Anti-Gagueira)
        if self.estado == "ARGS":
            # Proíbe keywords
            if token in self.keywords: return False, "Keyword em argumento"
            
            # Se o último foi uma variável, EXIGE separador
            last_was_var = self.ultimo_token.isidentifier() and self.ultimo_token not in self.keywords
            
            # Se o token atual é outra variável (e não tem virgula antes)
            if last_was_var:
                if token.isidentifier():
                    return False, "BLOQUEIO: Variável duplicada (Esperando ',' ou ')')"
                if token not in [",", ")"]:
                    return False, "Esperando separador"

        # 3. Proteção de Transição
        if self.estado == "TRANSICAO":
            if ":" not in token: return False, "Esperando ':'"

        # 4. Proteção de Corpo
        if self.estado == "CORPO":
            if self.ultimo_token == ":" or self.ultimo_token.endswith(":"):
                if token in [".", ",", ")", "]", "}"] or token == "(":
                     return False, "Início de bloco inválido"

        return True, "OK"

    def sugerir_correcao(self):
        # Intervenções de Resgate
        if self.estado == "ARGS_PRE": return "("
        if self.estado == "TRANSICAO": return ":"
        
        # Se travou no loop de argumentos
        if self.estado == "ARGS":
            # Se acabou de escrever uma var, fecha ou vírgula
            if self.ultimo_token.isidentifier() and self.ultimo_token not in self.keywords:
                return ")" # Fecha para sair do loop
            
        if self.estado == "CORPO" and (self.ultimo_token == ":" or self.ultimo_token.endswith(":")):
            return "with" 
            
        return None