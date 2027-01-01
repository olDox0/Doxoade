"""
BPE Tokenizer (Byte-Pair Encoding)
Implementação from-scratch para NanoGPT.
Resolve problema de representação: subpalavras em vez de caracteres.
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import List, Dict, Tuple, Optional


class BPETokenizer:
    """
    Tokenizador BPE (Byte-Pair Encoding).
    
    Algoritmo:
    1. Iniciar com vocabulário de caracteres únicos
    2. Contar frequência de todos os pares de símbolos adjacentes
    3. Fundir o par mais frequente em um novo símbolo
    4. Repetir até atingir vocab_size alvo
    """
    
    def __init__(self, vocab_size: int = 500):
        self.vocab_size = vocab_size
        self.vocab: Dict[str, int] = {}  # token -> id
        self.id_to_token: Dict[int, str] = {}  # id -> token
        self.merges: List[Tuple[str, str]] = []  # lista de merges aplicados
        self.bpe_ranks: Dict[Tuple[str, str], int] = {}  # (token1, token2) -> rank
        self.cache: Dict[str, List[str]] = {}  # cache de palavras tokenizadas
    
    def train(self, corpus: str, min_frequency: int = 2) -> None:
        """
        Treina o BPE no corpus fornecido.
        
        Args:
            corpus: Texto de treino
            min_frequency: Frequência mínima para considerar um par
        """
        print(f"Treinando BPE (vocab_size={self.vocab_size})...")
        
        # 1. Tokenizar corpus em palavras
        words = re.findall(r'\b\w+\b', corpus.lower())
        word_freq = Counter(words)
        
        print(f"  Palavras únicas: {len(word_freq)}")
        
        # 2. Inicializar vocabulário com caracteres únicos
        all_chars = set()
        for word in word_freq.keys():
            all_chars.update(word)
        
        # Adicionar caracteres especiais
        all_chars.update([' ', '<unk>', '<pad>', '<s>', '</s>'])
        
        for i, char in enumerate(sorted(all_chars)):
            self.vocab[char] = i
            self.id_to_token[i] = char
        
        print(f"  Vocab inicial (caracteres): {len(self.vocab)}")
        
        # 3. Representar palavras como lista de caracteres
        word_splits: Dict[str, List[str]] = {}
        for word in word_freq.keys():
            word_splits[word] = list(word) + ['</w>']  # marcar fim de palavra
        
        # 4. Iterativamente fundir pares mais frequentes
        merge_idx = 0
        
        while len(self.vocab) < self.vocab_size:
            # Contar frequência de todos os pares
            pair_freq: Counter = Counter()
            
            for word, symbols in word_splits.items():
                freq = word_freq[word]
                for i in range(len(symbols) - 1):
                    pair = (symbols[i], symbols[i+1])
                    pair_freq[pair] += freq
            
            if not pair_freq:
                break
            
            # Encontrar par mais frequente
            best_pair, best_freq = pair_freq.most_common(1)[0]
            
            if best_freq < min_frequency:
                print(f"  Parando: frequência mínima ({min_frequency}) não atingida")
                break
            
            # Criar novo token
            new_token = ''.join(best_pair)
            if new_token not in self.vocab:
                self.vocab[new_token] = len(self.vocab)
                self.id_to_token[self.vocab[new_token]] = new_token
                self.merges.append(best_pair)
                self.bpe_ranks[best_pair] = merge_idx
                merge_idx += 1
            
            # Aplicar merge em todas as palavras
            for word, symbols in word_splits.items():
                new_symbols = []
                i = 0
                while i < len(symbols):
                    if i < len(symbols) - 1 and (symbols[i], symbols[i+1]) == best_pair:
                        new_symbols.append(new_token)
                        i += 2
                    else:
                        new_symbols.append(symbols[i])
                        i += 1
                word_splits[word] = new_symbols
            
            if merge_idx % 50 == 0:
                print(f"  Merge {merge_idx}: {best_pair} → {new_token} (freq={best_freq})")
        
        print(f"  Vocab final: {len(self.vocab)} tokens")
        print(f"  Merges aplicados: {len(self.merges)}")
        
        # 5. Limpar cache
        self.cache.clear()
    
    def _get_bpe_tokens(self, word: str) -> List[str]:
        """Aplica BPE em uma palavra."""
        if word in self.cache:
            return self.cache[word]
        
        # Iniciar com caracteres
        tokens = list(word) + ['</w>']
        
        # Aplicar merges em ordem de prioridade
        while len(tokens) > 1:
            # Encontrar par com menor rank (maior prioridade)
            best_pair = None
            best_rank = float('inf')
            
            for i in range(len(tokens) - 1):
                pair = (tokens[i], tokens[i+1])
                if pair in self.bpe_ranks:
                    rank = self.bpe_ranks[pair]
                    if rank < best_rank:
                        best_rank = rank
                        best_pair = pair
            
            if best_pair is None:
                break
            
            # Aplicar merge
            new_tokens = []
            i = 0
            while i < len(tokens):
                if i < len(tokens) - 1 and (tokens[i], tokens[i+1]) == best_pair:
                    new_tokens.append(''.join(best_pair))
                    i += 2
                else:
                    new_tokens.append(tokens[i])
                    i += 1
            tokens = new_tokens
        
        self.cache[word] = tokens
        return tokens
    
    def encode(self, text: str) -> List[int]:
        """
        Codifica texto em lista de token IDs.
        
        Args:
            text: Texto para codificar
        
        Returns:
            Lista de token IDs
        """
        # Tokenizar em palavras
        words = re.findall(r'\b\w+\b|\s+', text.lower())
        
        token_ids = []
        for word in words:
            if word.isspace():
                # Espaço como token
                if ' ' in self.vocab:
                    token_ids.append(self.vocab[' '])
            else:
                # Aplicar BPE na palavra
                bpe_tokens = self._get_bpe_tokens(word)
                for token in bpe_tokens:
                    if token in self.vocab:
                        token_ids.append(self.vocab[token])
                    else:
                        # Token desconhecido
                        token_ids.append(self.vocab.get('<unk>', 0))
        
        return token_ids
    
    def decode(self, token_ids: List[int]) -> str:
        """
        Decodifica lista de token IDs em texto.
        
        Args:
            token_ids: Lista de token IDs
        
        Returns:
            Texto decodificado
        """
        tokens = []
        for tid in token_ids:
            if tid in self.id_to_token:
                tokens.append(self.id_to_token[tid])
            else:
                tokens.append('<unk>')
        
        # Reconstruir texto
        text = ''
        for token in tokens:
            if token == '</w>':
                text += ' '
            elif token == ' ':
                text += ' '
            elif token.endswith('</w>'):
                text += token[:-4] + ' '
            else:
                text += token
        
        # Limpar espaços extras
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def save(self, path: Path) -> None:
        """Salva o tokenizer em arquivo JSON."""
        data = {
            'vocab_size': self.vocab_size,
            'vocab': self.vocab,
            'id_to_token': {str(k): v for k, v in self.id_to_token.items()},
            'merges': self.merges,
            'bpe_ranks': {f"{k[0]}|{k[1]}": v for k, v in self.bpe_ranks.items()},
        }
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Tokenizer salvo em {path}")
    
    def load(self, path: Path) -> None:
        """Carrega o tokenizer de arquivo JSON."""
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.vocab_size = data['vocab_size']
        self.vocab = data['vocab']
        self.id_to_token = {int(k): v for k, v in data['id_to_token'].items()}
        self.merges = [tuple(m) for m in data['merges']]
        self.bpe_ranks = {tuple(k.split('|')): v for k, v in data['bpe_ranks'].items()}
        
        print(f"Tokenizer carregado de {path}")
        print(f"  Vocab: {len(self.vocab)} tokens")
        print(f"  Merges: {len(self.merges)}")
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do tokenizer."""
        return {
            'vocab_size': len(self.vocab),
            'merges_count': len(self.merges),
            'cache_size': len(self.cache),
        }


if __name__ == "__main__":
    # Teste básico
    tokenizer = BPETokenizer(vocab_size=200)
    
    corpus = """
    the quick brown fox jumps over the lazy dog
    the dog barks at the fox
    a quick brown dog runs in the park
    """
    
    tokenizer.train(corpus, min_frequency=1)
    
    # Teste encode/decode
    text = "the quick brown fox"
    encoded = tokenizer.encode(text)
    decoded = tokenizer.decode(encoded)
    
    print(f"\nTeste:")
    print(f"  Original: {text}")
    print(f"  Encoded: {encoded}")
    print(f"  Decoded: {decoded}")
    print(f"  Round-trip OK: {text == decoded}")
