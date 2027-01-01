"""
Debug BPE: identificar problemas de OOV e decode
"""
import sys
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.bpe_tokenizer import BPETokenizer
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    prepare_shakespeare_data, NanoGPTDataLoader
)


def debug_oov():
    """Debug de palavras OOV (out-of-vocabulary)."""
    print("\n" + "="*80)
    print("DEBUG: Palavras OOV no BPE")
    print("="*80)
    
    # Carregar tokenizer
    tokenizer = BPETokenizer()
    tokenizer.load(Path("doxoade/research/machine_learning/data/bpe_tokenizer_300.json"))
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    full_text = loader.decode(loader.train_data)
    
    # Extrair palavras únicas
    import re
    words = re.findall(r'\b\w+\b', full_text.lower())
    unique_words = sorted(set(words))
    
    print(f"\nCorpus: {len(full_text)} caracteres, {len(unique_words)} palavras únicas")
    
    # Testar cada palavra
    oov_words = []
    for word in unique_words:
        encoded = tokenizer.encode(word)
        decoded = tokenizer.decode(encoded)
        
        if decoded != word:
            oov_words.append((word, encoded, decoded))
    
    print(f"\nPalavras OOV: {len(oov_words)}/{len(unique_words)}")
    
    if oov_words:
        print("\nExemplos de palavras OOV:")
        for word, encoded, decoded in oov_words[:20]:
            tokens = [tokenizer.id_to_token[tid] for tid in encoded]
            print(f"  '{word}' → {tokens} → '{decoded}'")
    
    # Analisar vocab
    print(f"\nVocab size: {len(tokenizer.vocab)}")
    print(f"Tokens no vocab: {sorted(tokenizer.vocab.keys())[:50]}")
    
    # Verificar se 'q' está no vocab
    if 'q' in tokenizer.vocab:
        print(f"\n[x] 'q' está no vocab (id={tokenizer.vocab['q']})")
    else:
        print(f"\n[!] 'q' NÃO está no vocab")
    
    # Verificar merges com 'q'
    q_merges = [m for m in tokenizer.merges if 'q' in m]
    print(f"\nMerges envolvendo 'q': {q_merges}")


def debug_decode_bug():
    """Debug do bug de decode."""
    print("\n" + "="*80)
    print("DEBUG: Bug de Decode")
    print("="*80)
    
    tokenizer = BPETokenizer()
    tokenizer.load(Path("doxoade/research/machine_learning/data/bpe_tokenizer_300.json"))
    
    test_cases = [
        "question",
        "quick",
        "fox",
        "the quick brown fox",
    ]
    
    for text in test_cases:
        print(f"\n--- '{text}' ---")
        
        # Encode
        encoded = tokenizer.encode(text)
        tokens = [tokenizer.id_to_token[tid] for tid in encoded]
        print(f"  Encoded: {encoded}")
        print(f"  Tokens:  {tokens}")
        
        # Decode manual
        decoded_manual = ''
        for token in tokens:
            if token == '</w>':
                decoded_manual += ' '
            elif token == ' ':
                decoded_manual += ' '
            elif token.endswith('</w>'):
                decoded_manual += token[:-4] + ' '
            else:
                decoded_manual += token
        
        decoded_manual = ' '.join(decoded_manual.split())
        print(f"  Decoded (manual): '{decoded_manual}'")
        
        # Decode automático
        decoded_auto = tokenizer.decode(encoded)
        print(f"  Decoded (auto):   '{decoded_auto}'")
        
        # Verificar
        if decoded_auto != text:
            print(f"  [!] MISMATCH: esperado '{text}', obtido '{decoded_auto}'")


def test_with_larger_corpus():
    """Testa BPE com corpus maior."""
    print("\n" + "="*80)
    print("TESTE: BPE com Corpus Maior")
    print("="*80)
    
    # Criar corpus artificial maior
    corpus = """
    the quick brown fox jumps over the lazy dog
    the dog barks at the fox
    a quick brown dog runs in the park
    the park is big and green
    the fox is quick and clever
    the dog is lazy but friendly
    they play together every day
    the sun shines bright in the sky
    the birds sing in the trees
    the flowers bloom in the garden
    """ * 10  # Repetir 10x para ter mais dados
    
    print(f"\nCorpus artificial: {len(corpus)} caracteres")
    
    # Treinar BPE
    tokenizer = BPETokenizer(vocab_size=300)
    tokenizer.train(corpus, min_frequency=2)
    
    # Testar
    test_cases = [
        "the quick brown fox",
        "question",
        "programming language",
    ]
    
    print("\nTestes:")
    for text in test_cases:
        encoded = tokenizer.encode(text)
        decoded = tokenizer.decode(encoded)
        tokens = [tokenizer.id_to_token[tid] for tid in encoded]
        
        print(f"\n  '{text}'")
        print(f"    Tokens: {tokens[:15]}{'...' if len(tokens) > 15 else ''}")
        print(f"    Decoded: '{decoded}'")
        print(f"    Round-trip: {'✓' if text == decoded else '✗'}")


if __name__ == "__main__":
    debug_oov()
    debug_decode_bug()
    test_with_larger_corpus()
