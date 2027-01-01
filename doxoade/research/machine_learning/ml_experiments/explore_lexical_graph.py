# explore_lexical_graph.py
# Explorar estrutura do lexical_graph.sqlite (schema atual: nodes + edges)
# Objetivo: Mapear oportunidades de integração com NanoGPT
import sqlite3
import sys
from pathlib import Path
from collections import Counter

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

# Caminho correto
DB_PATH = _project_root / "language" / "build" / "lexical_graph.sqlite"


def explore_database():
    """Explora a estrutura e conteúdo do lexical_graph.sqlite."""
    print("\n" + "=" * 80)
    print("EXPLORANDO: lexical_graph.sqlite (grafo léxico unificado)")
    print("=" * 80)
    
    if not DB_PATH.exists():
        print(f"\n[ERRO] Banco não encontrado: {DB_PATH}")
        return
    
    conn = sqlite3.connect(str(DB_PATH))
    
    # 1. Listar tabelas
    print("\n[1] Tabelas disponíveis:")
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    for table in tables:
        print(f"  - {table[0]}")
    
    # 2. Explorar cada tabela
    print("\n[2] Estrutura das tabelas:")
    for table_name in [t[0] for t in tables]:
        print(f"\n--- {table_name} ---")
        
        # Schema
        schema = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        print("Colunas:")
        for col in schema:
            print(f"  {col[1]:<20} {col[2]:<15} {col[3] if col[3] else ''}")
        
        # Contagem
        count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"Registros: {count}")
        
        # Amostra
        if count > 0:
            print("Amostra (primeiros 5):")
            sample = conn.execute(f"SELECT * FROM {table_name} LIMIT 5").fetchall()
            for row in sample:
                print(f"  {row}")
    
    # 3. Meta-informações
    print("\n[3] Meta-informações:")
    meta = conn.execute("SELECT key, value FROM meta").fetchall()
    for key, value in meta:
        print(f"  {key:<25} = {value}")
    
    # 4. Estatísticas do grafo
    print("\n[4] Estatísticas do grafo léxico:")
    
    # Distribuição por idioma
    langs = conn.execute("SELECT lang, COUNT(*) FROM nodes GROUP BY lang").fetchall()
    print(f"  Distribuição de nodes por idioma:")
    for lang, count in langs:
        print(f"    {lang}: {count}")
    
    # Tipos de edges
    edge_types = conn.execute("SELECT type, COUNT(*) FROM edges GROUP BY type").fetchall()
    print(f"  Tipos de relações:")
    for etype, count in edge_types:
        print(f"    {etype}: {count}")
    
    # Grau médio dos nodes
    avg_degree = conn.execute("""
        SELECT AVG(degree) FROM (
            SELECT src_id as node, COUNT(*) as degree FROM edges GROUP BY src_id
        )
    """).fetchone()[0]
    print(f"  Grau médio de saída: {avg_degree:.2f}")
    
    # 5. Consultas úteis para integração com NanoGPT
    print("\n[5] Consultas para integração com NanoGPT:")
    
    # Exemplo 1: Buscar traduções de uma palavra (direct)
    print("\n  Exemplo 1: Traduções de 'love' (edge type = direct)")
    result = conn.execute("""
        SELECT n_src.lemma_raw, n_src.lang, n_dst.lemma_raw, n_dst.lang, e.type
        FROM edges e
        JOIN nodes n_src ON e.src_id = n_src.id
        JOIN nodes n_dst ON e.dst_id = n_src.id
        WHERE n_src.lemma_norm = 'love' AND e.type = 'direct'
        LIMIT 10
    """).fetchall()
    
    # Corrigir a query (dst_id deve vir de e.dst_id, não e.src_id)
    result = conn.execute("""
        SELECT n_src.lemma_raw, n_src.lang, n_dst.lemma_raw, n_dst.lang, e.type
        FROM edges e
        JOIN nodes n_src ON e.src_id = n_src.id
        JOIN nodes n_dst ON e.dst_id = n_dst.id
        WHERE n_src.lemma_norm = 'love' AND e.type = 'direct'
        LIMIT 10
    """).fetchall()
    
    if result:
        for row in result:
            print(f"    {row[0]} ({row[1]}) -> {row[2]} ({row[3]}) [{row[4]}]")
    else:
        print("    (sem resultados)")
    
    # Exemplo 2: Buscar sinônimos de uma palavra
    print("\n  Exemplo 2: Sinônimos de 'happy' (edge type = synonym)")
    result = conn.execute("""
        SELECT n_dst.lemma_raw, n_dst.lang
        FROM edges e
        JOIN nodes n_src ON e.src_id = n_src.id
        JOIN nodes n_dst ON e.dst_id = n_dst.id
        WHERE n_src.lemma_norm = 'happy' AND e.type = 'synonym'
        LIMIT 10
    """).fetchall()
    
    if result:
        for row in result:
            print(f"    -> {row[0]} ({row[1]})")
    else:
        print("    (sem resultados)")
    
    # Exemplo 3: Palavras com mais conexões (hubs)
    print("\n  Exemplo 3: Top 10 palavras com mais conexões (hubs)")
    result = conn.execute("""
        SELECT n.lemma_raw, n.lang, COUNT(e.id) as n_connections
        FROM nodes n
        JOIN edges e ON n.id = e.src_id
        GROUP BY n.id
        ORDER BY n_connections DESC
        LIMIT 10
    """).fetchall()
    for row in result:
        print(f"    {row[0]} ({row[1]}): {row[2]} conexões")
    
    # Exemplo 4: Palavras que são traduzidas para PT
    print("\n  Exemplo 4: Palavras EN com tradução para PT (amostra)")
    result = conn.execute("""
        SELECT n_src.lemma_raw, n_dst.lemma_raw
        FROM edges e
        JOIN nodes n_src ON e.src_id = n_src.id
        JOIN nodes n_dst ON e.dst_id = n_dst.id
        WHERE n_src.lang = 'en' AND n_dst.lang = 'pt' AND e.type = 'direct'
        LIMIT 10
    """).fetchall()
    for row in result:
        print(f"    {row[0]} -> {row[1]}")
    
    # 6. Análise para integração com NanoGPT
    print("\n[6] Análise para integração com NanoGPT:")
    
    # Quantas palavras do Shakespeare estão no grafo?
    print("\n  [Teste] Cobertura do vocabulário Shakespeare no grafo:")
    
    # Carregar vocabulário Shakespeare
    from doxoade.research.machine_learning.ml_core.from_scratch.data_loader import (
        prepare_shakespeare_data, NanoGPTDataLoader
    )
    
    data_dir = "doxoade/research/machine_learning/data/shakespeare_char"
    if not (Path(data_dir) / 'train.bin').exists():
        prepare_shakespeare_data(data_dir)
    
    loader = NanoGPTDataLoader(data_dir, block_size=64)
    full_text = loader.decode(loader.train_data)
    
    # Extrair palavras (simplificado)
    import re
    words = re.findall(r'\b[a-zA-Z]+\b', full_text)
    unique_words = set(w.lower() for w in words)
    
    print(f"    Palavras únicas no Shakespeare: {len(unique_words)}")
    
    # Verificar cobertura
    covered = 0
    not_covered = []
    for word in unique_words:
        result = conn.execute(
            "SELECT COUNT(*) FROM nodes WHERE lemma_norm = ?", (word,)
        ).fetchone()
        if result[0] > 0:
            covered += 1
        else:
            not_covered.append(word)
    
    coverage_pct = covered / len(unique_words) * 100
    print(f"    Cobertas no grafo: {covered} ({coverage_pct:.1f}%)")
    print(f"    Não cobertas: {len(not_covered)}")
    
    if not_covered:
        print(f"    Exemplos não cobertos: {not_covered[:10]}")
    
    # 7. Oportunidades de integração
    print("\n[7] Oportunidades de integração com NanoGPT:")
    print("""
    [A] Knowledge-Augmented Embeddings
        - Inicializar embeddings do NanoGPT com vetores do grafo léxico
        - Palavras semanticamente similares ficam próximas no espaço vetorial
        - Reduz tempo de treino few-shot
    
    [B] Loss Estrutural Baseada em Sinônimos
        - Penalizar o modelo quando gera palavras semanticamente distantes
          do contexto, mas sinônimas são aceitáveis
        - Usar edges 'synonym' como "zona de tolerância"
    
    [C] Tokenização Híbrida com Conhecimento Léxico
        - Tokens especiais para palavras frequentes no grafo (ex: "love", "happy")
        - Expansão do vocabulário com base em hubs do grafo
    
    [D] Attention com Máscaras Léxicas
        - Heads especializados em relações de sinonímia
        - Heads especializados em relações de tradução
    
    [E] Validação Semântica da Geração
        - Usar o grafo para validar se palavras geradas fazem sentido
          no contexto (ex: "love" pode ser seguido de sinônimos de "happy")
    """)
    
    conn.close()
    
    print("\n" + "=" * 80)
    print("[x] Exploração concluída!")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    explore_database()
