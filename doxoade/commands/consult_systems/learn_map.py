# doxoade/commands/consult_systems/learn_map.py
"""
Motor da Trilha de Aprendizado (Camada de Percurso).

Responsabilidade (Thoth):
- Carregar o mapa pedagógico de `skill_tree_map.json`
- Validar pré-requisitos entre nós
- Calcular próximo nó elegível baseado em eventos do aprendiz
- Persistir metadados em `consult_learn.db` (tabelas trail_node, trail_edge, node_doc)

Separação de Concerns (ProDeNov §2.1.6):
- Este módulo NÃO lida com eventos do aprendiz (→ learn_events.py)
- Este módulo NÃO lida com busca FTS5 (→ doc_indexer.py)
- Este módulo NÃO lida com auditoria do acervo (→ learn_audit.py)

Banco de dados:
- Usa `~/.doxoade/consult_learn.db` (separado do FTS5 para sobreviver a rebuilds)
"""
from __future__ import annotations

import os
import sys
import json
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple

_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)


class LearnMap:
    """
    Motor da trilha de aprendizado.

    Um nó de trilha agrupa 2-5 documentos do acervo sob um objetivo pedagógico.
    Exemplo:
        nó "control_flow" → [py4e/ch03, 30days/day_09, cheatsheet/conditionals]

    Atributos:
        db_path: caminho do banco consult_learn.db
        json_path: caminho do skill_tree_map.json
    """

    def __init__(
        self,
        db_path: Optional[Path] = None,
        json_path: Optional[Path] = None,
    ):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_learn.db")
        self.json_path = json_path or (
            Path(__file__).resolve().parents[2] / "docs" / "Protocols" / "skill_tree_map.json"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._edges: List[Tuple[str, str, str]] = []
        self._loaded = False

    def init_db(self) -> None:
        """
        Cria as tabelas do banco consult_learn.db se não existirem.

        Tabelas:
            trail_node (id, via, nivel, titulo, evidencia)
            trail_edge (de, para, tipo)
            node_doc   (node_id, path, papel)

        DoD:
            - Banco criado sem erro
            - Tabelas existem após chamada
            - Idempotente (pode chamar múltiplas vezes)
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trail_node (
                    id TEXT PRIMARY KEY,
                    via INTEGER,
                    nivel INTEGER,
                    titulo TEXT,
                    evidencia TEXT
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trail_edge (
                    de TEXT,
                    para TEXT,
                    tipo TEXT,
                    PRIMARY KEY (de, para, tipo)
                );
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS node_doc (
                    node_id TEXT,
                    path TEXT,
                    papel TEXT,
                    PRIMARY KEY (node_id, path)
                );
            """)
            conn.commit()
        finally:
            conn.close()

    def load_from_json(self, json_path: Optional[Path] = None) -> int:
        """
        Carrega o mapa pedagógico do JSON para a memória e persiste no DB.

        Args:
            json_path: caminho do skill_tree_map.json (padrão: self.json_path)

        Returns:
            Número de nós carregados

        DoD:
            - JSON válido é parseado sem erro
            - Nós são inseridos em trail_node
            - Arestas são inseridos em trail_edge
            - node_doc é populado com docs de cada nó
            - Retorna contagem > 0
        """
        path = json_path or self.json_path
        if not path.exists():
            raise FileNotFoundError(f"Mapa pedagógico não encontrado: {path}")

        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.init_db()
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.execute("DELETE FROM trail_node;")
            conn.execute("DELETE FROM trail_edge;")
            conn.execute("DELETE FROM node_doc;")

            nodes_count = 0
            for via_id, via_data in data.get('vias', {}).items():
                for habilidade in via_data.get('habilidades', []):
                    node_id = habilidade['id']
                    conn.execute(
                        "INSERT INTO trail_node (id, via, nivel, titulo, evidencia) VALUES (?, ?, ?, ?, ?);",
                        (node_id, habilidade['via'], habilidade['nivel'], habilidade['titulo'], habilidade.get('evidencia', ''))
                    )
                    nodes_count += 1

                    for prereq in habilidade.get('pre_requisitos', []):
                        conn.execute(
                            "INSERT OR IGNORE INTO trail_edge (de, para, tipo) VALUES (?, ?, 'requer');",
                            (node_id, prereq)
                        )

                    for libera in habilidade.get('libera', []):
                        conn.execute(
                            "INSERT OR IGNORE INTO trail_edge (de, para, tipo) VALUES (?, ?, 'libera');",
                            (node_id, libera)
                        )

                    for doc in habilidade.get('docs', []):
                        conn.execute(
                            "INSERT OR IGNORE INTO node_doc (node_id, path, papel) VALUES (?, ?, ?);",
                            (node_id, doc['path'], doc.get('papel', 'teoria'))
                        )

            conn.commit()
            self._loaded = True
            return nodes_count
        finally:
            conn.close()

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """
        Retorna metadados de um nó específico.

        Args:
            node_id: identificador do nó (ex: "control_flow")

        Returns:
            Dict com {id, via, nivel, titulo, evidencia, docs} ou None se não existe
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, via, nivel, titulo, evidencia FROM trail_node WHERE id = ?;",
                (node_id,)
            )
            row = cursor.fetchone()
            if not row:
                return None

            return {
                'id': row[0],
                'via': row[1],
                'nivel': row[2],
                'titulo': row[3],
                'evidencia': row[4],
                'docs': self.get_docs_for_node(node_id)
            }
        finally:
            conn.close()

    def get_docs_for_node(self, node_id: str) -> List[Dict[str, str]]:
        """
        Lista os documentos do acervo associados a um nó.

        Args:
            node_id: identificador do nó

        Returns:
            Lista de {path, papel} onde papel ∈ {teoria, pratica, diagnostico, exercicio}
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT path, papel FROM node_doc WHERE node_id = ? ORDER BY papel;",
                (node_id,)
            )
            return [{'path': row[0], 'papel': row[1]} for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_prerequisites(self, node_id: str) -> List[str]:
        """
        Lista os pré-requisitos de um nó.

        Args:
            node_id: identificador do nó

        Returns:
            Lista de node_ids que devem ser concluídos antes deste
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT para FROM trail_edge WHERE de = ? AND tipo = 'requer';",
                (node_id,)
            )
            return [row[0] for row in cursor.fetchall()]
        finally:
            conn.close()

    def get_next_nodes_for(
        self,
        completed_nodes: Set[str],
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Calcula os próximos nós elegíveis baseado nos nós já concluídos.

        Um nó é elegível se todos os seus pré-requisitos estão em completed_nodes.

        Args:
            completed_nodes: conjunto de node_ids já concluídos pelo aprendiz
            limit: máximo de nós a retornar

        Returns:
            Lista de dicts {id, titulo, via, nivel, prereqs_faltando}
            ordenada por (nivel, via)
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id, via, nivel, titulo FROM trail_node;")
            all_nodes = cursor.fetchall()

            eligible = []
            for node_id, via, nivel, titulo in all_nodes:
                if node_id in completed_nodes:
                    continue

                prereqs = self.get_prerequisites(node_id)
                missing = [p for p in prereqs if p not in completed_nodes]

                if not missing:
                    eligible.append({
                        'id': node_id,
                        'titulo': titulo,
                        'via': via,
                        'nivel': nivel,
                        'prereqs_faltando': []
                    })

            eligible.sort(key=lambda x: (x['nivel'], x['via'], x['id']))
            return eligible[:limit]
        finally:
            conn.close()

    def get_all_nodes(self) -> List[Dict[str, Any]]:
        """
        Lista todos os nós do mapa.

        Returns:
            Lista de dicts {id, via, nivel, titulo}
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, via, nivel, titulo FROM trail_node ORDER BY via, nivel, id;"
            )
            return [
                {'id': row[0], 'via': row[1], 'nivel': row[2], 'titulo': row[3]}
                for row in cursor.fetchall()
            ]
        finally:
            conn.close()

    def validate_graph(self) -> List[str]:
        """
        Valida a integridade do grafo pedagógico.

        Returns:
            Lista de mensagens de erro (vazia se tudo ok)
        """
        errors = []
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()

            cursor.execute("SELECT de, para FROM trail_edge WHERE tipo = 'requer';")
            for de, para in cursor.fetchall():
                cursor2 = conn.cursor()
                cursor2.execute("SELECT id FROM trail_node WHERE id = ?;", (para,))
                if not cursor2.fetchone():
                    errors.append(f"Pré-requisito '{para}' do nó '{de}' não existe")

            cursor.execute("""
                SELECT n.id FROM trail_node n
                LEFT JOIN node_doc d ON n.id = d.node_id
                WHERE d.node_id IS NULL;
            """)
            for row in cursor.fetchall():
                errors.append(f"Nó '{row[0]}' não tem documentos associados")

            return errors
        finally:
            conn.close()

    def render_tree(self, via: Optional[int] = None, max_depth: int = 2) -> str:
        """
        Renderiza a árvore pedagógica em texto.

        Args:
            via: filtrar por via específica (None = todas)
            max_depth: profundidade máxima de renderização

        Returns:
            String formatada com árvore de nós
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            if via is not None:
                cursor.execute(
                    "SELECT id, via, nivel, titulo FROM trail_node WHERE via = ? ORDER BY nivel, id;",
                    (via,)
                )
            else:
                cursor.execute(
                    "SELECT id, via, nivel, titulo FROM trail_node ORDER BY via, nivel, id;"
                )

            nodes = cursor.fetchall()
            lines = []

            for node_id, via_num, nivel, titulo in nodes:
                cursor2 = conn.cursor()
                cursor2.execute(
                    "SELECT COUNT(*) FROM node_doc WHERE node_id = ?;",
                    (node_id,)
                )
                doc_count = cursor2.fetchone()[0]

                indent = "  " * nivel
                lines.append(f"{indent}├── {titulo} ({doc_count} docs)")

            return "\n".join(lines)
        finally:
            conn.close()


if __name__ == "__main__":
    print("🗺️  LearnMap — Implementação da Fase 1 (Consult Pedagógico)")
    print("=" * 70)

    lm = LearnMap()
    print(f"✓ LearnMap instanciado")
    print(f"  DB path:   {lm.db_path}")
    print(f"  JSON path: {lm.json_path}")

    lm.init_db()
    print("✓ init_db() funcional")

    try:
        count = lm.load_from_json()
        print(f"✓ load_from_json() carregou {count} nós")
    except FileNotFoundError as e:
        print(f"⚠️  {e}")

    node = lm.get_node("control_flow")
    if node:
        print(f"✓ get_node('control_flow'): {node['titulo']} (Via {node['via']}, Nível {node['nivel']})")
    else:
        print("⚠️  Nó 'control_flow' não encontrado (JSON pode não existir)")

    next_nodes = lm.get_next_nodes_for(set(), limit=5)
    print(f"✓ get_next_nodes_for(set()): {len(next_nodes)} nós elegíveis")

    print("=" * 70)
    print("✅ LearnMap funcional — pronto para integração!")
