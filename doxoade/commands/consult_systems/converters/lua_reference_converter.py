# -*- coding: utf-8 -*-
"""
Lua 5.4 Reference Manual Converter.

Ingestão do manual oficial de referência do Lua 5.4 (fonte livre, lua.org).
Relevância estratégica: o Doxly/Lite XL é scriptado em Lua, então ter a
referência completa offline é essencial para desenvolver e debugar a própria IDE.

Fase 3 do Consult 2.0 — Expansão de Fontes (Sistemas / Linguagens parceiras)
"""
from __future__ import annotations
import re
import sys
import urllib.request
import html as html_lib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

_converters_dir = Path(__file__).resolve().parent
if str(_converters_dir) not in sys.path:
    sys.path.insert(0, str(_converters_dir))

try:
    from .base_converter import BaseCanonicalConverter
except (ImportError, ValueError):
    from base_converter import BaseCanonicalConverter

try:
    from ..doc_indexer import DocIndexer
except (ImportError, ValueError):
    from doxoade.commands.consult_systems.doc_indexer import DocIndexer


class LuaReferenceConverter(BaseCanonicalConverter):
    category = "lua_reference"
    canonical_filename = "lua_reference.jsonl"
    default_source_url = "https://www.lua.org/manual/5.4/manual.html"

    # Títulos de ruído que não viram documento (TOC, título principal)
    SKIP_TITLES = {
        "contents",
        "indice",
        "lua 5.4 reference manual",
        "table of contents",
    }

    def convert(self, source_url: Optional[str] = None) -> Path:
        url = source_url or self.default_source_url
        print(f"\n[*] 📥 Baixando Lua 5.4 Reference Manual...")
        print(f"    {url}")
        req = urllib.request.Request(
            url, headers={"User-Agent": "Doxoade-Ingestor/1.0 (LuaRef)"}
        )
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw_html = resp.read().decode("utf-8", errors="replace")
        print(f"[*] HTML recebido ({len(raw_html) / 1024:.1f} KB).")

        indexer = DocIndexer()
        records: List[Dict[str, Any]] = []

        chunks = self._chunk_by_headers(raw_html)
        print(f"[*] {len(chunks)} seções detectadas.")

        for slug, title, body_html in chunks:
            try:
                md = indexer.html_to_markdown(
                    f"<div>{body_html}</div>", title_fallback=title
                )
            except Exception:
                continue

            if len(md) < 150:
                continue

            uid = f"lua/5.4/{slug}"
            content = (
                f"# {title}\n\n"
                f"> Fonte: Lua 5.4 Reference Manual — lua.org\n\n"
                f"{md.strip()}"
            )
            records.append({
                "uid": uid,
                "path": uid,
                "category": self.category,
                "title": f"Lua 5.4 — {title}",
                "keywords": self.extract_keywords(title, content, max_words=45),
                "content": content,
            })
            print(f"  ✔ [OK] {title[:50]}... ({len(content)} bytes)")

        print(f"\n[*] Total: {len(records)} seções do manual Lua 5.4.")
        return self.save_canonical(records)

    def _chunk_by_headers(self, html: str) -> List[Tuple[str, str, str]]:
        """
        Divide o HTML em chunks por <h1>/<h2> (capítulos do manual).

        Returns:
            Lista de tuplas (slug, title, body_html).
        """
        pattern = re.compile(r"<h([12])[^>]*>(.*?)</h\1>", re.DOTALL | re.IGNORECASE)
        matches = list(pattern.finditer(html))
        chunks: List[Tuple[str, str, str]] = []

        for i, m in enumerate(matches):
            title_raw = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            title = html_lib.unescape(title_raw)

            # Pula títulos de ruído (TOC, título principal)
            if title.lower().strip() in self.SKIP_TITLES:
                continue

            # Remove numeração inicial para o slug, mas mantém no título
            title_for_slug = re.sub(r"^[\d\.\-–]+\s*", "", title)
            slug = self.slugify(title_for_slug)
            if not slug:
                continue

            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(html)
            body = html[start:end]

            # Filtra seções muito pequenas (só TOC ou cabeçalhos)
            if len(body) < 300:
                continue

            chunks.append((slug, title, body))

        return chunks


def run_converter():
    LuaReferenceConverter().convert()


if __name__ == "__main__":
    run_converter()
