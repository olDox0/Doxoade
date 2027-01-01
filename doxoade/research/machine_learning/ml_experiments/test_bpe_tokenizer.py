"""
Teste do BPE Tokenizer com Shakespeare
Valida compressão, round-trip e qualidade da tokenização.
"""
import sys
import time
from pathlib import Path

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.bpe_tokenizer import BPETokenizer
from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
    prepare_shakespeare_data, NanoGPTDataLoader
)


def test_bpe_on_shakespeare():
    """Testa BPE no corpus Shakespeare."""
    print("\n" + "="*80)
    print("TESTE: BPE Tokenizer no Shakespeare")
    print("="*80)
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    full_text = loader.decode(loader.train_data)
    
    print(f"\nCorpus Shakespeare:")
    print(f"  Tamanho: {len(full_text)} caracteres")
    print(f"  Primeiros 200 chars: {full_text[:200]}...")
    
    # Treinar BPE com diferentes vocab sizes
    vocab_sizes = [100, 200, 300, 500]
    
    results = []
    
    for vocab_size in vocab_sizes:
        print(f"\n{'='*80}")
        print(f"Treinando BPE com vocab_size={vocab_size}")
        print(f"{'='*80}")
        
        tokenizer = BPETokenizer(vocab_size=vocab_size)
        
        t0 = time.perf_counter()
        tokenizer.train(full_text, min_frequency=2)
        t1 = time.perf_counter()
        
        train_time = t1 - t0
        
        # Estatísticas
        stats = tokenizer.get_stats()
        
        # Teste de compressão
        encoded = tokenizer.encode(full_text)
        compression_ratio = len(full_text) / len(encoded)
        
        # Teste de round-trip
        decoded = tokenizer.decode(encoded)
        round_trip_ok = (decoded == full_text)
        
        # Teste com frase específica
        test_phrase = "to be or not to be that is the question"
        test_encoded = tokenizer.encode(test_phrase)
        test_decoded = tokenizer.decode(test_encoded)
        
        print(f"\nResultados:")
        print(f"  Tempo de treino: {train_time:.2f}s")
        print(f"  Vocab final: {stats['vocab_size']} tokens")
        print(f"  Merges aplicados: {stats['merges_count']}")
        print(f"  Compressão: {compression_ratio:.2f}x ({len(full_text)} chars → {len(encoded)} tokens)")
        print(f"  Round-trip OK: {round_trip_ok}")
        print(f"  Frase teste: '{test_phrase}'")
        print(f"    Encoded: {test_encoded[:20]}...")
        print(f"    Decoded: '{test_decoded}'")
        
        results.append({
            'vocab_size': vocab_size,
            'train_time': train_time,
            'vocab_final': stats['vocab_size'],
            'merges': stats['merges_count'],
            'compression': compression_ratio,
            'round_trip_ok': round_trip_ok,
        })
        
        # Salvar tokenizer
        save_path = Path(f"doxoade/research/machine_learning/data/bpe_tokenizer_{vocab_size}.json")
        tokenizer.save(save_path)
    
    # Resumo comparativo
    print(f"\n{'='*80}")
    print("RESUMO COMPARATIVO")
    print(f"{'='*80}")
    
    print(f"\n{'Vocab Size':<12} {'Tempo':<10} {'Vocab Final':<12} {'Merges':<10} {'Compressão':<12} {'Round-trip':<12}")
    print("-"*80)
    
    for r in results:
        print(f"{r['vocab_size']:<12} {r['train_time']:<10.2f}s {r['vocab_final']:<12} "
              f"{r['merges']:<10} {r['compression']:<12.2f}x {'✓' if r['round_trip_ok'] else '✗':<12}")
    
    # Análise
    print(f"\n{'='*80}")
    print("ANÁLISE")
    print(f"{'='*80}")
    
    # Melhor compressão
    best_compression = max(results, key=lambda x: x['compression'])
    print(f"\nMelhor compressão: vocab_size={best_compression['vocab_size']} ({best_compression['compression']:.2f}x)")
    
    # Verificar se round-trip funciona
    all_round_trip_ok = all(r['round_trip_ok'] for r in results)
    if all_round_trip_ok:
        print(f"\n[x] Round-trip perfeito em todos os vocab sizes")
    else:
        print(f"\n[!] Round-trip falhou em alguns vocab sizes")
        for r in results:
            if not r['round_trip_ok']:
                print(f"    vocab_size={r['vocab_size']}")
    
    # Recomendação
    print(f"\n{'='*80}")
    print("RECOMENDAÇÃO")
    print(f"{'='*80}")
    
    # Escolher vocab_size com melhor trade-off compressão/tempo
    recommended = max(results, key=lambda x: x['compression'] / max(x['train_time'], 0.1))
    
    print(f"\nRecomendado: vocab_size={recommended['vocab_size']}")
    print(f"  Compressão: {recommended['compression']:.2f}x")
    print(f"  Tempo de treino: {recommended['train_time']:.2f}s")
    print(f"  Vocab final: {recommended['vocab_final']} tokens")
    
    print(f"\n{'='*80}")
    print("[x] Teste BPE concluído!")
    print("="*80 + "\n")


def test_bpe_examples():
    """Testa BPE com exemplos específicos."""
    print("\n" + "="*80)
    print("TESTE: BPE com Exemplos Específicos")
    print("="*80)
    
    # Carregar tokenizer treinado
    tokenizer_path = Path("doxoade/research/machine_learning/data/bpe_tokenizer_300.json")
    if not tokenizer_path.exists():
        print(f"\n[!] Tokenizer não encontrado: {tokenizer_path}")
        print("    Execute test_bpe_on_shakespeare() primeiro")
        return
    
    tokenizer = BPETokenizer()
    tokenizer.load(tokenizer_path)
    
    # Exemplos de teste
    examples = [
        "to be or not to be",
        "the quick brown fox",
        "python programming language",
        "machine learning model",
        "natural language processing",
    ]
    
    print(f"\nExemplos de tokenização:")
    print("-"*80)
    
    for text in examples:
        encoded = tokenizer.encode(text)
        decoded = tokenizer.decode(encoded)
        
        # Mostrar tokens
        tokens = [tokenizer.id_to_token[tid] for tid in encoded]
        
        print(f"\n  Original: '{text}'")
        print(f"  Tokens ({len(encoded)}): {tokens[:15]}{'...' if len(tokens) > 15 else ''}")
        print(f"  Decoded: '{decoded}'")
        print(f"  Round-trip: {'✓' if text == decoded else '✗'}")
    
    print(f"\n{'='*80}")
    print("[x] Teste de exemplos concluído!")
    print("="*80 + "\n")


if __name__ == "__main__":
    test_bpe_on_shakespeare()
    test_bpe_examples()
