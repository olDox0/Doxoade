# doxoade/commands/consult_systems/learn_events.py
"""
Event Sourcing do Aprendiz (Camada de Evidência).

Responsabilidade (Hades):
- Registrar eventos de aprendizado (query, read, harvest, error, node_complete)
- Persistir em tabela append-only (NUNCA UPDATE/DELETE)
- Derivar estado atual do aprendiz a partir dos eventos
- Triangular sinais (busca × leitura × erro) para sugerir nó adequado

Separação de Concerns (ProDeNov §2.1.6):
- Este módulo NÃO lida com a estrutura do mapa (→ learn_map.py)
- Este módulo NÃO lida com busca FTS5 (→ doc_indexer.py)
- Este módulo NÃO lida com auditoria do acervo (→ learn_audit.py)

Princípio fundamental:
- Estado do aprendiz é DERIVADO dos eventos, nunca armazenado diretamente.
"""
from __future__ import annotations

import os
import sys
import sqlite3
import time
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from collections import defaultdict

_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

# Tipos de eventos suportados
EVENT_QUERY = "query"
EVENT_READ = "read"
EVENT_HARVEST = "harvest"
EVENT_ERROR = "error"
EVENT_NODE_COMPLETE = "node_complete"

VALID_EVENT_KINDS = {EVENT_QUERY, EVENT_READ, EVENT_HARVEST, EVENT_ERROR, EVENT_NODE_COMPLETE}


class LearnEvents:
    """Motor de event sourcing do aprendiz."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".doxoade" / "consult_learn.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_table()

    def _ensure_table(self) -> None:
        """Cria a tabela de eventos se não existir."""
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS learn_event (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts REAL DEFAULT (strftime('%s', 'now')),
                    kind TEXT NOT NULL,
                    node_id TEXT,
                    path TEXT,
                    payload TEXT
                );
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_event_kind ON learn_event(kind);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_event_node ON learn_event(node_id);")
            conn.commit()
        finally:
            conn.close()

    def record(
        self,
        kind: str,
        node_id: Optional[str] = None,
        path: Optional[str] = None,
        payload: Optional[Any] = None,
    ) -> float:
        """Registra um evento de aprendizado (append-only)."""
        if kind not in VALID_EVENT_KINDS:
            raise ValueError(f"Kind inválido: {kind}. Válidos: {VALID_EVENT_KINDS}")

        payload_str = json.dumps(payload) if isinstance(payload, (dict, list)) else str(payload) if payload else None

        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO learn_event (kind, node_id, path, payload) VALUES (?, ?, ?, ?);",
                (kind, node_id, path, payload_str)
            )
            conn.commit()
            return cursor.lastrowid  # Retorna o ID como confirmação
        finally:
            conn.close()

    def record_query(self, term: str, num_results: int, node_id: Optional[str] = None) -> float:
        """Atalho para registrar evento de busca."""
        return self.record(EVENT_QUERY, node_id=node_id, payload={"term": term, "results": num_results})

    def record_read(self, path: str, node_id: Optional[str] = None) -> float:
        """Atalho para registrar evento de leitura."""
        return self.record(EVENT_READ, node_id=node_id, path=path)

    def record_error(self, error_type: str, path: Optional[str] = None, node_id: Optional[str] = None) -> float:
        """Atalho para registrar evento de erro."""
        return self.record(EVENT_ERROR, node_id=node_id, path=path, payload={"error_type": error_type})

    def record_node_complete(self, node_id: str) -> float:
        """Marca um nó como concluído."""
        return self.record(EVENT_NODE_COMPLETE, node_id=node_id)

    def derive_state(self) -> Dict[str, Any]:
        """
        Deriva o estado atual do aprendiz a partir dos eventos.
        """
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            
            # 1. Nós concluídos
            cursor.execute("SELECT DISTINCT node_id FROM learn_event WHERE kind = ? AND node_id IS NOT NULL;", (EVENT_NODE_COMPLETE,))
            completed_nodes = {row[0] for row in cursor.fetchall() if row[0]}

            # 2. Nós em progresso (lidos mas não concluídos)
            cursor.execute("SELECT DISTINCT node_id FROM learn_event WHERE kind = ? AND node_id IS NOT NULL;", (EVENT_READ,))
            all_read_nodes = {row[0] for row in cursor.fetchall() if row[0]}
            in_progress_nodes = all_read_nodes - completed_nodes

            # 3. Lacunas (nós com erros registrados)
            cursor.execute("SELECT DISTINCT node_id FROM learn_event WHERE kind = ? AND node_id IS NOT NULL;", (EVENT_ERROR,))
            lacunas = {row[0] for row in cursor.fetchall() if row[0]}

            # 4. Calcular Via e Nível atuais (baseado no nó concluído de maior nível)
            current_via = 0
            current_nivel = 0
            
            if completed_nodes:
                placeholders = ",".join(["?"] * len(completed_nodes))
                cursor.execute(f"""
                    SELECT via, nivel FROM trail_node 
                    WHERE id IN ({placeholders}) 
                    ORDER BY nivel DESC, via DESC 
                    LIMIT 1;
                """, tuple(completed_nodes))
                row = cursor.fetchone()
                if row:
                    current_via, current_nivel = row[0], row[1]

            return {
                "completed_nodes": list(completed_nodes),
                "in_progress_nodes": list(in_progress_nodes),
                "lacunas": list(lacunas),
                "current_via": current_via,
                "current_nivel": current_nivel,
                "total_events": cursor.execute("SELECT COUNT(*) FROM learn_event;").fetchone()[0]
            }
        finally:
            conn.close()

    def triangulate(self) -> Dict[str, Any]:
        """
        Triangula os 3 sinais do aprendiz para detectar divergências.
        Ex: Busca nível 3 (asyncio) + erro nível 1 (indentação) → sugere revisar Via 0.
        """
        state = self.derive_state()
        sugestoes = []

        # Regra simples de triangulação: Se há lacunas (erros), sugerir revisar
        if state["lacunas"]:
            sugestoes.append({
                "tipo": "revisao_por_erro",
                "mensagem": f"Detectamos dificuldades em: {', '.join(state['lacunas'][:3])}. Recomendamos revisar estes nós antes de avançar.",
                "nos_alvo": state["lacunas"]
            })

        # Regra: Se está buscando coisas avançadas mas não concluiu o básico
        # (Isso exigiria uma query mais complexa cruzando com o mapa, mantemos simples por enquanto)
        
        return {
            "state": state,
            "divergencias_detectadas": len(sugestoes) > 0,
            "sugestoes": sugestoes
        }

    def get_activity_timeline(self, days: int = 7) -> List[Dict[str, Any]]:
        """Gera timeline de atividade dos últimos N dias."""
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            cursor = conn.cursor()
            cutoff_ts = time.time() - (days * 86400)
            
            cursor.execute("""
                SELECT DATE(ts, 'unixepoch', 'localtime') as day, kind, COUNT(*) as count
                FROM learn_event
                WHERE ts >= ?
                GROUP BY day, kind
                ORDER BY day DESC;
            """, (cutoff_ts,))
            
            timeline = defaultdict(lambda: {"total": 0, "by_kind": defaultdict(int)})
            for row in cursor.fetchall():
                day, kind, count = row
                timeline[day]["total"] += count
                timeline[day]["by_kind"][kind] += count
                
            return [{"date": k, **v} for k, v in sorted(timeline.items(), reverse=True)]
        finally:
            conn.close()


if __name__ == "__main__":
    print("📊 LearnEvents — Implementação da Fase 2 (Consult Pedagógico)")
    print("=" * 70)

    le = LearnEvents()
    print(f"✓ LearnEvents instanciado")
    print(f"  DB path: {le.db_path}")

    # Teste de registro
    print("\n📝 Registrando eventos de teste...")
    le.record_query("asyncio", 5, node_id="concurrent")
    le.record_read("python/stdlib/asyncio", node_id="concurrent")
    le.record_error("IndentationError", node_id="control_flow")
    le.record_node_complete("var_types")
    print("✓ Eventos registrados com sucesso.")

    # Teste de derivação de estado
    print("\n🧠 Derivando estado...")
    state = le.derive_state()
    print(f"  • Via atual: {state['current_via']} | Nível: {state['current_nivel']}")
    print(f"  • Concluídos: {state['completed_nodes']}")
    print(f"  • Em progresso: {state['in_progress_nodes']}")
    print(f"  • Lacunas (erros): {state['lacunas']}")

    # Teste de triangulação
    print("\n🔺 Triangulando sinais...")
    tri = le.triangulate()
    if tri["divergencias_detectadas"]:
        for sug in tri["sugestoes"]:
            print(f"  ⚠️  {sug['mensagem']}")
    else:
        print("  ✓ Nenhuma divergência grave detectada.")

    print("=" * 70)
    print("✅ LearnEvents funcional — pronto para integração nos hooks do CLI!")
