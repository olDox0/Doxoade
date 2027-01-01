# doxoade/research/machine_learning/ml_core/from_scratch/data_loader.py
"""
Data Loader para NanoGPT em NumPy puro.
Compativel com o formato do nanoGPT original (Andrej Karpathy):
  - train.bin / val.bin (uint16 tokens)
  - meta.pkl com stoi, itos, vocab_size

Autor: Dionisio (Lab ML)
Data: 2027-01-01
"""
import os
import pickle
import numpy as np
from typing import Tuple, Optional, Dict
from pathlib import Path


class NanoGPTDataLoader:
    """
    Data Loader para NanoGPT.
    
    Formato esperado:
      data_dir/
        train.bin   (uint16 tokens)
        val.bin     (uint16 tokens)
        meta.pkl    (dict com stoi, itos, vocab_size)
    """
    
    def __init__(self, data_dir: str, block_size: int):
        self.data_dir = Path(data_dir)
        self.block_size = block_size
        
        # Carregar meta
        meta_path = self.data_dir / 'meta.pkl'
        if meta_path.exists():
            with open(meta_path, 'rb') as f:
                meta = pickle.load(f)
            self.stoi = meta.get('stoi', None)
            self.itos = meta.get('itos', None)
            self.vocab_size = meta.get('vocab_size', None)
            print(f"[DataLoader] Meta carregado: vocab_size={self.vocab_size}")
        else:
            print(f"[DataLoader] meta.pkl nao encontrado em {meta_path}")
            self.stoi = None
            self.itos = None
            self.vocab_size = None
        
        # Carregar dados (memmap para eficiencia)
        train_path = self.data_dir / 'train.bin'
        val_path = self.data_dir / 'val.bin'
        
        if not train_path.exists():
            raise FileNotFoundError(f"train.bin nao encontrado em {train_path}")
        
        self.train_data = np.memmap(str(train_path), dtype=np.uint16, mode='r')
        print(f"[DataLoader] Train data: {len(self.train_data)} tokens")
        
        if val_path.exists():
            self.val_data = np.memmap(str(val_path), dtype=np.uint16, mode='r')
            print(f"[DataLoader] Val data: {len(self.val_data)} tokens")
        else:
            self.val_data = None
            print(f"[DataLoader] Val data nao encontrado, usando train como val")
        
        # Inferir vocab_size se nao estiver no meta
        if self.vocab_size is None:
            self.vocab_size = int(self.train_data.max()) + 1
            print(f"[DataLoader] vocab_size inferido: {self.vocab_size}")
    
    def get_batch(self, split: str, batch_size: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Retorna um batch de (x, y) onde y = x deslocado em 1.
        
        Args:
            split: 'train' ou 'val'
            batch_size: numero de sequencias no batch
        
        Returns:
            x: (batch_size, block_size) int64
            y: (batch_size, block_size) int64
        """
        data = self.train_data if split == 'train' else (self.val_data if self.val_data is not None else self.train_data)
        
        # Sample posicoes aleatorias
        max_start = len(data) - self.block_size
        if max_start <= 0:
            raise ValueError(f"Dataset muito pequeno: {len(data)} tokens < block_size {self.block_size}")
        
        ix = np.random.randint(0, max_start, size=batch_size)
        
        x = np.stack([data[i:i + self.block_size].astype(np.int64) for i in ix])
        y = np.stack([data[i + 1:i + 1 + self.block_size].astype(np.int64) for i in ix])
        
        return x, y
    
    def encode(self, text: str) -> np.ndarray:
        """Codifica texto em tokens."""
        if self.stoi is None:
            raise ValueError("stoi nao disponivel (meta.pkl nao carregado)")
        return np.array([self.stoi[c] for c in text], dtype=np.int64)
    
    def decode(self, tokens: np.ndarray) -> str:
        """Decodifica tokens em texto."""
        if self.itos is None:
            raise ValueError("itos nao disponivel (meta.pkl nao carregado)")
        return ''.join([self.itos[int(t)] for t in tokens])
    
    def estimate_loss(self, model, n_batches: int = 10, batch_size: int = 4) -> Dict[str, float]:
        """
        Estima a loss em train/val usando multiplas batches.
        
        Args:
            model: NanoGPT model
            n_batches: numero de batches para estimar
            batch_size: batch size
        
        Returns:
            dict com {'train': loss, 'val': loss}
        """
        from doxoade.research.machine_learning.ml_experiments.test_nano_gpt_full_backward import (
            nano_gpt_forward_with_cache, compute_loss_and_grad
        )
        
        out = {}
        for split in ['train', 'val']:
            if split == 'val' and self.val_data is None:
                continue
            
            losses = []
            for _ in range(n_batches):
                x, y = self.get_batch(split, batch_size)
                _, loss, _ = nano_gpt_forward_with_cache(model, x, y)
                losses.append(loss)
            
            out[split] = float(np.mean(losses))
        
        return out


# ============================================================================
# PREPARACAO DE DADOS
# ============================================================================

def prepare_char_data(input_file: str, output_dir: str, val_split: float = 0.1):
    """
    Prepara dados character-level a partir de um arquivo de texto.
    
    Cria:
      - train.bin (uint16 tokens)
      - val.bin (uint16 tokens)
      - meta.pkl (stoi, itos, vocab_size)
    
    Args:
        input_file: caminho do arquivo de texto
        output_dir: diretorio de saida
        val_split: fracao de dados para validacao
    """
    print(f"\n[Prepare] Lendo {input_file}...")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    print(f"[Prepare] Texto: {len(text)} caracteres")
    
    # Criar vocabulario (character-level)
    chars = sorted(list(set(text)))
    vocab_size = len(chars)
    stoi = {ch: i for i, ch in enumerate(chars)}
    itos = {i: ch for i, ch in enumerate(chars)}
    
    print(f"[Prepare] Vocabulario: {vocab_size} caracteres")
    print(f"[Prepare] Primeiros 50 chars: {repr(text[:50])}")
    
    # Codificar texto
    tokens = np.array([stoi[c] for c in text], dtype=np.uint16)
    
    # Split train/val
    n = int(len(tokens) * (1 - val_split))
    train_data = tokens[:n]
    val_data = tokens[n:]
    
    print(f"[Prepare] Train: {len(train_data)} tokens")
    print(f"[Prepare] Val: {len(val_data)} tokens")
    
    # Salvar
    os.makedirs(output_dir, exist_ok=True)
    
    train_path = os.path.join(output_dir, 'train.bin')
    val_path = os.path.join(output_dir, 'val.bin')
    meta_path = os.path.join(output_dir, 'meta.pkl')
    
    train_data.tofile(train_path)
    val_data.tofile(val_path)
    
    meta = {
        'stoi': stoi,
        'itos': itos,
        'vocab_size': vocab_size,
    }
    with open(meta_path, 'wb') as f:
        pickle.dump(meta, f)
    
    print(f"[Prepare] Dados salvos em {output_dir}")
    print(f"[Prepare]   train.bin: {train_path}")
    print(f"[Prepare]   val.bin: {val_path}")
    print(f"[Prepare]   meta.pkl: {meta_path}")
    
    return stoi, itos, vocab_size


# ============================================================================
# DATASET DE TESTE: SHAKESPEARE
# ============================================================================

SHAKESPEARE_TEXT = """
First Citizen:
Before we proceed any further, hear me speak.

All:
Speak, speak.

First Citizen:
You are all resolved rather to die than to famish?

All:
Resolved. resolved.

First Citizen:
First, you know Caius Marcius is chief enemy to the people.

All:
We know't, we know't.

First Citizen:
Let us kill him, and we'll have corn at our own price.
Is't a verdict?

All:
No more talking on't; let it be done: away, away!

Second Citizen:
One word, good citizens.

First Citizen:
We are accounted poor citizens, the patricians good.
What authority surfeits on would relieve us: if they
would yield us but the superfluity, while it were
wholesome, we might guess they relieved us humanely;
but they think we are too dear: the leanness that
afflicts us, the object of our misery, is as an
inventory to particularise their abundance; our
sufferance is a gain to them Let us revenge this with
our pikes, ere we become rakes: for the gods know I
speak this in hunger for bread, and not in thirst
for revenge.

KING RICHARD III:
Now is the winter of our discontent
Made glorious summer by this sun of York;
And all the clouds that lour'd upon our house
In the deep bosom of the ocean buried.
Now are our brows bound with victorious wreaths;
Our bruised arms hung up for monuments;
Our stern alarums changed to merry meetings,
Our dreadful marches to delightful measures.
Grim-visaged war hath smooth'd his wrinkled front;
And now, instead of mounting barded steeds
To fright the souls of fearful adversaries,
He capers nimbly in a lady's chamber
To the lascivious pleasing of a lute.

HORATIO:
Whither wilt thou lead me, Horatio?

MARCELLUS:
The same, my lord.

HORATIO:
Piece of night, I prithee, if thou hast eyes,
Look on the night's black aspect; for the earth
Hath been a stage to act great arguments
On't, and the stars have lighted on their spheres.

KING LEAR:
Blow, winds, and crack your cheeks! rage! blow!
You cataracts and hurricanoes, spout
Till you have drench'd our steeples, drown'd the cocks!
You sulphurous and thought-executing fires,
Vaunt-couriers to oak-cleaving thunderbolts,
Singe my white head! And thou, all-shaking thunder,
Smite flat the thick rotundity o' the world!
Crack nature's moulds, all germens spill at once,
That make ingrateful man!
"""


def prepare_shakespeare_data(output_dir: str):
    """Prepara dataset Shakespeare character-level."""
    # Salvar texto temporariamente
    temp_file = os.path.join(output_dir, '_shakespeare_temp.txt')
    os.makedirs(output_dir, exist_ok=True)
    
    with open(temp_file, 'w', encoding='utf-8') as f:
        f.write(SHAKESPEARE_TEXT)
    
    # Preparar dados
    stoi, itos, vocab_size = prepare_char_data(temp_file, output_dir, val_split=0.1)
    
    # Limpar arquivo temporario
    os.remove(temp_file)
    
    return stoi, itos, vocab_size


# ============================================================================
# TESTE
# ============================================================================

def test_data_loader():
    """Testa o data loader com Shakespeare."""
    print("\n" + "=" * 80)
    print("TESTE: Data Loader com Shakespeare")
    print("=" * 80)
    
    # Preparar dados
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    prepare_shakespeare_data(data_dir)
    
    # Carregar data loader
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    
    # Testar get_batch
    print(f"\n[TESTE] get_batch:")
    x, y = loader.get_batch('train', batch_size=4)
    print(f"  x shape: {x.shape}")
    print(f"  y shape: {y.shape}")
    print(f"  x dtype: {x.dtype}")
    print(f"  y dtype: {y.dtype}")
    print(f"  x range: [{x.min()}, {x.max()}]")
    
    # Verificar que y = x deslocado
    # Para cada sequencia, y[i] deve ser igual a x[i+1]
    match = True
    for b in range(x.shape[0]):
        if not np.array_equal(x[b, 1:], y[b, :-1]):
            match = False
            break
    print(f"  y == x shifted: {match}")
    
    # Testar encode/decode
    print(f"\n[TESTE] encode/decode:")
    test_text = "Hello, World!"
    encoded = loader.encode(test_text)
    decoded = loader.decode(encoded)
    print(f"  Texto original: {repr(test_text)}")
    print(f"  Encoded: {encoded[:20]}...")
    print(f"  Decoded: {repr(decoded)}")
    print(f"  Match: {test_text == decoded}")
    
    print("\n" + "=" * 80)
    print("[x] Data Loader funcionando!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    test_data_loader()
