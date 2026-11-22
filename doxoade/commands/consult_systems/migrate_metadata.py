# -*- coding: utf-8 -*-
"""
Migration Script — Script de migração para adicionar metadados enriquecidos ao banco.

Este script popula os novos campos (tags, difficulty, related_paths) na tabela docs
para documentos já existentes no banco FTS5.

Fase 1 do Consult 2.0 — Aprimoramento de Busca
"""
from __future__ import annotations
import os
import sys
from pathlib import Path
from typing import Optional
import sqlite3
import json

# Fallback de import para funcionamento standalone e dentro do pacote
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

from difficulty_classifier import DifficultyClassifier


def migrate_all(db_path: Optional[Path] = None) -> int:
    """
    Executa a migração completa de metadados para todos os documentos.
    
    Adiciona os campos:
    - tags: Tags semânticas extraídas do conteúdo
    - difficulty: Nível de dificuldade (beginner/intermediate/advanced)
    - related_paths: JSON array de paths relacionados (inicialmente vazio)
    
    Args:
        db_path: Caminho para o banco SQLite. Se None, usa o padrão.
    
    Returns:
        Número de documentos migrados.
    """
    if db_path is None:
        db_path = Path.home() / ".doxoade" / "consult_docs_fts5.db"
    
    if not db_path.exists():
        print(f"❌ Banco não encontrado: {db_path}")
        return 0
    
    print(f"🔄 Iniciando migração de metadados...")
    print(f"   Banco: {db_path}")
    
    conn = sqlite3.connect(str(db_path), timeout=60.0)
    
    try:
        # Adiciona colunas se não existirem
        _add_columns_if_missing(conn)
        
        # Popula difficulty
        count_difficulty = _populate_difficulty(conn)
        print(f"   ✔ {count_difficulty} documentos classificados por dificuldade")
        
        # Popula tags (inicialmente baseado em category)
        count_tags = _populate_tags(conn)
        print(f"   ✔ {count_tags} documentos com tags populadas")
        
        # Popula related_paths (inicialmente vazio)
        count_related = _populate_related_paths(conn)
        print(f"   ✔ {count_related} documentos com related_paths inicializado")
        
        conn.commit()
        print(f"\n✅ Migração concluída com sucesso!")
        
        return count_difficulty
    
    except Exception as e:
        conn.rollback()
        print(f"\n❌ Erro durante migração: {e}")
        return 0
    
    finally:
        conn.close()


def _add_columns_if_missing(conn: sqlite3.Connection) -> None:
    """
    Adiciona as novas colunas à tabela docs se não existirem.
    
    Args:
        conn: Conexão SQLite.
    """
    cursor = conn.cursor()
    
    # Verifica colunas existentes
    cursor.execute("PRAGMA table_info(docs);")
    existing_cols = {row[1] for row in cursor.fetchall()}
    
    # Adiciona tags se não existir
    if 'tags' not in existing_cols:
        print("   ➕ Adicionando coluna 'tags'...")
        conn.execute("ALTER TABLE docs ADD COLUMN tags TEXT;")
    
    # Adiciona difficulty se não existir
    if 'difficulty' not in existing_cols:
        print("   ➕ Adicionando coluna 'difficulty'...")
        conn.execute("ALTER TABLE docs ADD COLUMN difficulty TEXT;")
    
    # Adiciona related_paths se não existir
    if 'related_paths' not in existing_cols:
        print("   ➕ Adicionando coluna 'related_paths'...")
        conn.execute("ALTER TABLE docs ADD COLUMN related_paths TEXT;")


def _populate_tags(conn: sqlite3.Connection) -> int:
    """
    Popula o campo tags para todos os documentos.
    
    Tags são extraídas da categoria e de palavras-chave do título.
    
    Args:
        conn: Conexão SQLite.
    
    Returns:
        Número de documentos atualizados.
    """
    cursor = conn.cursor()
    
    # Busca todos os documentos
    cursor.execute("SELECT path, category, title FROM docs;")
    docs = cursor.fetchall()
    
    updated = 0
    for path, category, title in docs:
        # Extrai tags da categoria
        tags = set()
        if category:
            tags.add(category)
            
            # Extrai subcategorias do path
            parts = path.split('/')
            if len(parts) > 1:
                tags.add(parts[0])  # python, c, git, etc.
                if len(parts) > 2:
                    tags.add(f"{parts[0]}/{parts[1]}")  # python/basic, python/advanced, etc.
        
        # Extrai palavras-chave do título
        if title:
            # Remove palavras comuns
            title_lower = title.lower()
            keywords = [
                w for w in title_lower.split()
                if len(w) > 3 and w not in {'the', 'and', 'for', 'with', 'from', 'this', 'that'}
            ]
            tags.update(keywords[:5])  # Top 5 palavras do título
        
        tags_json = json.dumps(list(tags), ensure_ascii=False)
        
        cursor.execute(
            "UPDATE docs SET tags = ? WHERE path = ?;",
            (tags_json, path)
        )
        updated += 1
    
    return updated


def _populate_difficulty(conn: sqlite3.Connection) -> int:
    """
    Popula o campo difficulty para todos os documentos.
    
    Args:
        conn: Conexão SQLite.
    
    Returns:
        Número de documentos atualizados.
    """
    cursor = conn.cursor()
    
    # Busca todos os documentos
    cursor.execute("SELECT path, title, content FROM docs;")
    docs = cursor.fetchall()
    
    classifier = DifficultyClassifier()
    updated = 0
    
    for path, title, content in docs:
        # Combina título + conteúdo para classificação
        full_text = f"{title or ''} {content or ''}"
        difficulty = classifier.classify(full_text)
        
        cursor.execute(
            "UPDATE docs SET difficulty = ? WHERE path = ?;",
            (difficulty, path)
        )
        updated += 1
    
    return updated


def _populate_related_paths(conn: sqlite3.Connection) -> int:
    """
    Popula o campo related_paths para todos os documentos.
    
    Inicialmente, related_paths é um array vazio.
    Será populado na Fase 2 pelo RelationGraph.
    
    Args:
        conn: Conexão SQLite.
    
    Returns:
        Número de documentos atualizados.
    """
    cursor = conn.cursor()
    
    # Inicializa related_paths como array vazio
    cursor.execute("UPDATE docs SET related_paths = '[]' WHERE related_paths IS NULL;")
    
    # Conta documentos atualizados
    cursor.execute("SELECT COUNT(*) FROM docs;")
    count = cursor.fetchone()[0]
    
    return count


# ============================================================================
# TESTES BÁSICOS
# ============================================================================

if __name__ == "__main__":
    print("🔄 Migration Script — Implementação da Fase 1")
    print("=" * 60)
    
    # Executa migração
    count = migrate_all()
    
    print("\n" + "=" * 60)
    if count > 0:
        print(f"✅ Migração concluída: {count} documentos processados")
    else:
        print("⚠️  Nenhuma migração realizada (banco pode estar vazio ou inexistente)")
