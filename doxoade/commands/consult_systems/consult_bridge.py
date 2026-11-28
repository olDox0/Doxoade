# -*- coding: utf-8 -*-
"""Consult Bridge — ponte Python ↔ Doxly (Consult 2.0)."""
from __future__ import annotations
import os, sys, json, re, sqlite3, hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

# 🛡️ BOOTSTRAP DE IMPORT (Hermes) — funciona standalone OU como módulo
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", ".."))  # → raiz do projeto
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

DB_PATH = Path.home() / ".doxoade" / "consult_docs_fts5.db"

_SPHINX_NOISE = re.compile(
    r"(?i)^\s*(?:Theme|Auto Light Dark|Previous topic|Next topic|"
    r"Table of Contents|Page Source|Show Source|Quick search|"
    r"Copyright ©|Made with|On this page|Skip to content)\b.*$"
)

def _strip_sphinx_noise(text: str) -> str:
    if not text: return ""
    out, in_fence = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence; out.append(line); continue
        if in_fence or not _SPHINX_NOISE.match(line):
            out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()

def _connect() -> Optional[sqlite3.Connection]:
    if not DB_PATH.exists(): return None
    try: return sqlite3.connect(str(DB_PATH), timeout=15.0)
    except Exception: return None

def _fts_query(term: str) -> str:
    clean = re.sub(r"[^\w\s]", " ", term).strip()
    tokens = clean.split()
    if not tokens: return ""
    if len(tokens) <= 3:
        return " OR ".join(f'"{t}"*' for t in tokens)
    return " ".join(f'"{t}"' for t in tokens[:3])

# ── Helpers com import RELATIVO → ABSOLUTO (tolerante) ──
def get_word_tree():
    try:
        try: from .word_tree import WordTree
        except ImportError: from doxoade.commands.consult_systems.word_tree import WordTree
        t = WordTree(); t.build_from_graph_db(); return t
    except Exception: return None

def get_relation_graph():
    try:
        try: from .relation_graph import RelationGraph
        except ImportError: from doxoade.commands.consult_systems.relation_graph import RelationGraph
        g = RelationGraph(); return g if g.is_built() else None
    except Exception: return None

def get_taxonomy_builder():
    try:
        try:
            from .taxonomy_builder import TaxonomyBuilder
        except ImportError:
            from doxoade.commands.consult_systems.taxonomy_builder import TaxonomyBuilder
        tax = TaxonomyBuilder(filter_noise=True); tax.build_from_docs_db(DB_PATH); return tax
    except Exception: return None

def cmd_autocomplete(prefix: str, limit: int = 5) -> Dict[str, Any]:
    tree = get_word_tree()
    if tree is None: return {"completions": [], "error": "WordTree indisponível"}
    try: return {"completions": tree.autocomplete(prefix, limit=limit)}
    except Exception as e: return {"completions": [], "error": str(e)}

def cmd_related_docs(path: str, limit: int = 5) -> Dict[str, Any]:
    graph = get_relation_graph()
    if graph is None: return {"related": [], "error": "RelationGraph indisponível"}
    try:
        rel = graph.get_related_docs(path, limit=limit)
        return {"related": [{"path": p, "similarity": round(s, 3)} for p, s in rel]}
    except Exception as e: return {"related": [], "error": str(e)}

def cmd_taxonomy_tree() -> Dict[str, Any]:
    tax = get_taxonomy_builder()
    if tax is None: return {"tree": {}, "error": "TaxonomyBuilder indisponível"}
    try:
        def build(p, depth, mx):
            if depth > mx: return {}
            res = {}
            for c in tax.get_children(p):
                cp = f"{p}/{c}" if p else c
                res[c] = {"count": tax.get_doc_count(cp), "children": build(cp, depth + 1, mx)}
            return res
        return {"tree": build("", 0, 3)}
    except Exception as e: return {"tree": {}, "error": str(e)}

# ── HARVEST — 🆕 lê da tabela `docs` (md_content COM fences) ──
_FENCE_RE = re.compile(r"```(\w*)\n(.*?)```", re.DOTALL)
_LANG_ORDER = {"python":0,"py":0,"c":1,"cpp":2,"bash":3,"sh":3,"shell":3,
               "batch":4,"lua":5,"json":6,"diff":7,"":8}

def _extract_blocks(content: str) -> List[Tuple[str, str]]:
    blocks = []
    for m in _FENCE_RE.finditer(content or ""):
        lang = (m.group(1) or "").strip().lower()
        code = m.group(2).strip("\n")
        if len(code) >= 20:
            blocks.append((lang, code))
    return blocks

def cmd_harvest_md(term: str, out_md: str) -> Dict[str, Any]:
    conn = _connect()
    if conn is None:
        Path(out_md).write_text("# ⚠️ Banco não encontrado.\n", encoding="utf-8")
        return {"error": "DB não encontrado"}
    try:
        rows = []
        fts = _fts_query(term)
        if fts:
            # JOIN: MATCH no docs_fts (ranking), content da tabela docs (com fences)
            try:
                rows = conn.execute(
                    """SELECT d.path, d.title, d.content
                       FROM docs d
                       JOIN docs_fts f ON d.path = f.path
                       WHERE docs_fts MATCH ?
                       ORDER BY rank LIMIT 25;""", (fts,)).fetchall()
            except sqlite3.OperationalError:
                rows = []
        if not rows and "/" in term:
            rows = conn.execute(
                "SELECT path, title, content FROM docs WHERE path LIKE ? "
                "ORDER BY length(path) LIMIT 25;", (f"%{term}%",)).fetchall()
        conn.close()

        seen, collected = set(), []
        for path, title, content in rows:
            title_clean = _strip_sphinx_noise(title or path)
            for lang, code in _extract_blocks(content):
                h = hashlib.md5(code.encode("utf-8", "ignore")).hexdigest()[:10]
                if h in seen: continue
                seen.add(h)
                collected.append({"lang": lang or "python", "code": code,
                                  "title": title_clean, "path": path, "hash": h})
        collected.sort(key=lambda b: (_LANG_ORDER.get(b["lang"], 9), b["path"]))

        by_lang: Dict[str, int] = {}
        for b in collected:
            by_lang[b["lang"]] = by_lang.get(b["lang"], 0) + 1
        lines = [f"# 🧾 Colheita de Código — `{term}`", "",
                 f"> {len(collected)} bloco(s) únicos em {len(by_lang)} linguagem(ns).", ""]
        for i, b in enumerate(collected, 1):
            lines += [f"## [{i}] {b['title']}  ·  `{b['lang']}`", "",
                      "```" + b["lang"], b["code"], "```", "",
                      f"↳ `{b['path']}`  ·  hash `{b['hash']}`", "", "---", ""]
        Path(out_md).parent.mkdir(parents=True, exist_ok=True)
        Path(out_md).write_text("\n".join(lines), encoding="utf-8")
        return {"blocks": len(collected), "by_lang": by_lang}
    except Exception as e:
        try:
            Path(out_md).write_text(
                f"# ⚠️ Erro no harvest\n\n```\n{type(e).__name__}: {e}\n```\n", encoding="utf-8")
        except Exception: pass
        return {"error": str(e)}

# ── INDEX — trie de prefixos como tabela Lua ──
def _lua_str(s: str) -> str:
    if s is None: return ""
    s = str(s).replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("\r", " ").replace("\n", "\\n").replace("\t", " ")
    return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", s)

def cmd_index_lua(out_lua: str) -> Dict[str, Any]:
    conn = _connect()
    if conn is None:
        Path(out_lua).write_text("return {tree={}}\n", encoding="utf-8")
        return {"error": "DB não encontrado"}
    try:
        paths = [r[0] for r in conn.execute("SELECT path FROM docs;").fetchall()]
        conn.close()
        root = {"children": {}, "count": 0}
        for p in paths:
            node = root
            for seg in [x for x in p.split("/") if x]:
                node["count"] += 1
                if seg not in node["children"]:
                    node["children"][seg] = {"children": {}, "count": 0, "leaf_path": None}
                node = node["children"][seg]
            node["count"] += 1
            node["leaf_path"] = p
        def emit(node, depth, mx):
            if depth > mx: return []
            out = []
            for label, child in sorted(node["children"].items(), key=lambda kv: -kv[1]["count"]):
                kids = emit(child, depth + 1, mx)
                path_lit = f'"{_lua_str(child["leaf_path"])}"' if child.get("leaf_path") else "nil"
                out.append('{label="' + _lua_str(label) + '", count=' + str(child["count"]) +
                           ', path=' + path_lit + ', children={' + ", ".join(kids) + '}}')
            return out
        body = ", ".join(emit(root, 0, 3))
        Path(out_lua).parent.mkdir(parents=True, exist_ok=True)
        Path(out_lua).write_text(f"return {{tree={{{body}}}}}\n", encoding="utf-8")
        return {"nodes": len(paths)}
    except Exception as e:
        try: Path(out_lua).write_text("return {tree={}}\n", encoding="utf-8")
        except Exception: pass
        return {"error": str(e)}

BRIDGE_LOG = Path.home() / ".doxoade" / "consult_bridge_last.log"


def _bridge_log(msg: str) -> None:
    """🦺 Diagnóstico (ProDeNov §3.1.6): toda invocação deixa rastro legível."""
    try:
        import datetime
        BRIDGE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with open(BRIDGE_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.datetime.now():%H:%M:%S}] {msg}\n")
    except Exception:
        pass


def _skill_map_path(extra: Optional[str] = None) -> Optional[Path]:
    candidates = []
    if extra:
        candidates.append(Path(extra))
    candidates += [
        Path(_HERE) / ".." / ".." / "docs" / "Protocols" / "skill_tree_map.json",
        Path(_HERE) / ".." / ".." / ".." / "docs" / "Protocols" / "skill_tree_map.json",
        Path.home() / ".doxoade" / "skill_tree_map.json",
    ]
    for c in candidates:
        try:
            if c.exists():
                _bridge_log(f"map resolvido: {c.resolve()}")
                return c.resolve()
        except Exception:
            continue
    _bridge_log("map NAO encontrado; candidatos: " + " | ".join(str(c) for c in candidates))
    return None


def _learn_state():
    """Retorna (nós concluídos, paths lidos) derivados do event sourcing."""
    done, read_paths = set(), set()
    ldb = Path.home() / ".doxoade" / "consult_learn.db"
    if not ldb.exists():
        return done, read_paths
    try:
        conn = sqlite3.connect(str(ldb), timeout=15.0)
        # 🦺 Guarda anti-duplicata (manual marking): 2º clique não spamma o event sourcing
        try:
            done_before = conn.execute(
                "SELECT COUNT(*) FROM learn_event "
                "WHERE kind='node_complete' AND node_id=?;", (node_id,)).fetchone()[0]
        except sqlite3.OperationalError:
            done_before = 0
        if done_before > 0:
            conn.close()
            return {"ok": True, "node": node_id, "already": True}
        for (nid,) in conn.execute(
            "SELECT DISTINCT node_id FROM learn_event "
            "WHERE kind='node_complete' AND node_id IS NOT NULL;"
        ):
            done.add(nid)
        for (p,) in conn.execute(
            "SELECT DISTINCT path FROM learn_event "
            "WHERE kind='read' AND path IS NOT NULL;"
        ):
            read_paths.add(p)
        conn.close()
    except Exception:
        pass
    return done, read_paths


def cmd_skill_tree(out_lua: str, map_path: Optional[str] = None) -> Dict[str, Any]:
    """Gera a árvore pedagógica (Vias→Nós→Docs) com status derivado dos eventos.

    🦺 Contratos anti-timeout (ProDeNov §5.2):
    - SEMPRE escreve out_lua (mesmo em erro) => polling Lua nunca expira às cegas.
    - Sempre deixa rastro em consult_bridge_last.log => diagnóstico sem tiro no escuro.
    """
    _bridge_log(f"skill_tree out={out_lua} map_arg={map_path}")

    def _emit(body: str) -> None:
        Path(out_lua).parent.mkdir(parents=True, exist_ok=True)
        Path(out_lua).write_text(body + "\n", encoding="utf-8")

    mp = _skill_map_path(map_path)
    if mp is None:
        _emit("return {vias={},stats={done=0,total=0},error='mapa nao encontrado'}")
        return {"error": "skill_tree_map.json não encontrado"}
    try:
        data = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:
        _bridge_log(f"skill_tree JSON invalido: {e}")
        _emit("return {vias={},stats={done=0,total=0},error='json invalido'}")
        return {"error": f"JSON inválido: {e}"}
    done, read_paths = _learn_state()
    total = 0
    via_lines: List[str] = []
    for via_key, via in (data.get("vias") or {}).items():
        via_lines.append('    {id="%s", nome="%s", nodes={' % (
            _lua_str(via.get("id", via_key)), _lua_str(via.get("nome", via_key))))
        for h in (via.get("habilidades") or []):
            nid = h.get("id", "")
            total += 1
            prereqs = h.get("pre_requisitos") or []
            docs = h.get("docs") or []
            if nid in done:
                status = "done"
            elif any(d.get("path") in read_paths for d in docs):
                status = "progress"
            elif all(p in done for p in prereqs):
                status = "eligible"
            else:
                status = "blocked"
            prereqs_lua = ", ".join('"%s"' % _lua_str(p) for p in prereqs)
            docs_lua = ", ".join(
                '{path="%s", papel="%s"}' % (
                    _lua_str(d.get("path", "")), _lua_str(d.get("papel", "teoria")))
                for d in docs)
            via_lines.append(
                '      {id="%s", titulo="%s", via=%d, nivel=%d, status="%s", prereqs={%s}, docs={%s}},' % (
                    _lua_str(nid), _lua_str(h.get("titulo", nid)),
                    int(h.get("via", 0) or 0), int(h.get("nivel", 0) or 0),
                    status, prereqs_lua, docs_lua))
        via_lines.append("    }},")
    body = "\n".join(
        ["return {", "  vias = {"] + via_lines + [
            "  },",
            "  stats = {done=%d, total=%d}," % (len(done), total),
            "}"])
    _emit(body)
    _bridge_log(f"skill_tree OK nodes={total} done={len(done)}")
    return {"nodes": total, "done": len(done)}


def cmd_complete_node(node_id: str) -> Dict[str, Any]:
    """Append-only: registra node_complete no event sourcing (mesmo banco do CLI)."""
    if not node_id:
        return {"ok": False, "error": "node_id vazio"}
    ldb = Path.home() / ".doxoade" / "consult_learn.db"
    try:
        conn = sqlite3.connect(str(ldb), timeout=15.0)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS learn_event ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "ts REAL DEFAULT (strftime('%s','now')),"
            "kind TEXT NOT NULL, node_id TEXT, path TEXT, payload TEXT);"
        )
        conn.execute(
            "INSERT INTO learn_event (kind, node_id) VALUES ('node_complete', ?);",
            (node_id,),
        )
        conn.commit()
        conn.close()
        return {"ok": True, "node": node_id}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Uso: consult_bridge.py <cmd> [args...]"})); sys.exit(1)
    cmd = sys.argv[1].lower()
    try:
        if cmd == "autocomplete":
            print(json.dumps(cmd_autocomplete(sys.argv[2] if len(sys.argv)>2 else "",
                  int(sys.argv[3]) if len(sys.argv)>3 else 5), ensure_ascii=False))
        elif cmd == "related_docs":
            print(json.dumps(cmd_related_docs(sys.argv[2] if len(sys.argv)>2 else "",
                  int(sys.argv[3]) if len(sys.argv)>3 else 5), ensure_ascii=False))
        elif cmd == "taxonomy_tree":
            print(json.dumps(cmd_taxonomy_tree(), ensure_ascii=False))
        elif cmd == "harvest":
            out = sys.argv[3] if len(sys.argv)>3 else str(Path.home()/".doxoade"/"consult_harvest.md")
            print(json.dumps(cmd_harvest_md(sys.argv[2] if len(sys.argv)>2 else "", out), ensure_ascii=False))
        elif cmd == "index":
            out = sys.argv[2] if len(sys.argv)>2 else str(Path.home()/".doxoade"/"consult_index.lua")
            print(json.dumps(cmd_index_lua(out), ensure_ascii=False))
        elif cmd == "skill_tree":
            out = sys.argv[2] if len(sys.argv) > 2 else str(Path.home() / ".doxoade" / "consult_skill_tree.lua")
            map_arg = sys.argv[3] if len(sys.argv) > 3 else None
            try:
                res = cmd_skill_tree(out, map_arg)
            except Exception as e:
                import traceback
                _bridge_log("skill_tree EXCECAO: " + traceback.format_exc(limit=8).replace("\n", " | "))
                try:
                    Path(out).parent.mkdir(parents=True, exist_ok=True)
                    Path(out).write_text(
                        "return {vias={},stats={done=0,total=0},error='" + _lua_str(str(e))[:120] + "'}\n",
                        encoding="utf-8")
                except Exception:
                    pass
                res = {"error": str(e)}
            print(json.dumps(res, ensure_ascii=False))
        elif cmd == "complete_node":
            nid = sys.argv[2] if len(sys.argv) > 2 else ""
            _bridge_log(f"complete_node {nid}")
            print(json.dumps(cmd_complete_node(nid), ensure_ascii=False))
        else:
            _bridge_log(f"comando desconhecido: {cmd} argv={sys.argv[1:]}")
            print(json.dumps({"error": f"Comando desconhecido: {cmd}"}))
    except Exception as e:
        import traceback
        _bridge_log("EXCECAO GLOBAL: " + traceback.format_exc(limit=8).replace("\n", " | "))
        print(json.dumps({"error": str(e)})); sys.exit(1)

if __name__ == "__main__":
    main()
