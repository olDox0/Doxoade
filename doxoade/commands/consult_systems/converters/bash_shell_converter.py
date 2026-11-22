# -*- coding: utf-8 -*-
"""
Bash Reference Manual Converter (Fase 3)

Baixa e processa o manual oficial do GNU Bash, convertendo HTML para Markdown
e indexando no banco FTS5 do Consult.

Múltiplas URLs de fallback para tolerância a falhas de rede.
"""
from __future__ import annotations
import os
import sys
import re
import json
import urllib.request
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

# Fallback de import
_base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if _base_dir not in sys.path:
    sys.path.insert(0, _base_dir)

try:
    from .base_converter import BaseCanonicalConverter
    from ..doc_indexer import DocIndexer
except ImportError:
    try:
        from consult_systems.converters.base_converter import BaseCanonicalConverter
        from consult_systems.doc_indexer import DocIndexer
    except ImportError:
        print("❌ Erro: Não foi possível importar dependências do BashConverter")
        sys.exit(1)


class BashShellConverter(BaseCanonicalConverter):
    """
    Converter para o GNU Bash Reference Manual.

    Fonte: Manual oficial do Bash em HTML
    Chunking: Por seções numeradas (1, 1.1, 1.2, etc.)
    Output: JSONL canônico para ingestão FTS5
    """

    category = "bash_reference"
    canonical_filename = "bash_shell.jsonl"

    # Múltiplas URLs de fallback (mirrors oficiais do GNU)
    SOURCE_URLS = [
        "https://www.gnu.org/software/bash/manual/bash.html",
        "https://ftp.gnu.org/gnu/bash/bash-doc/bash.html",
        "https://tiswww.case.edu/php/chet/bash/bash.html",
    ]

    def __init__(self):
        self.output_dir = Path.home() / ".doxoade" / "consult" / "canonical"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.output_path = self.output_dir / self.canonical_filename

    def convert(self, force: bool = False) -> int:
        """
        Baixa o manual do Bash, processa e salva como JSONL.

        Args:
            force: Se True, re-baixa mesmo que o arquivo já exista

        Returns:
            Número de registros salvos
        """
        if self.output_path.exists() and not force:
            print(f"📦 {self.canonical_filename} já existe, pulando download.")
            return self.output_path  # ✅ CORRETO - retorna Path

        print(f"\n[*] 📥 Baixando GNU Bash Reference Manual...")

        # Tenta cada URL até uma funcionar
        html_content = None
        for url in self.SOURCE_URLS:
            try:
                print(f"    Tentando: {url}")
                req = urllib.request.Request(
                    url,
                    headers={'User-Agent': 'Mozilla/5.0 (Consult System)'}
                )
                with urllib.request.urlopen(req, timeout=30) as response:
                    html_content = response.read().decode('utf-8')
                    print(f"    ✅ Sucesso! ({len(html_content)} bytes)")
                    break
            except Exception as e:
                print(f"    ❌ Falhou: {e}")
                continue

        if not html_content:
            print(f"❌ Todas as URLs falharam. Tente novamente mais tarde.")
            return 0

        print(f"[*] Processando HTML...")

        # Parse e chunking
        chunks = self._chunk_manual(html_content)
        print(f"[*] {len(chunks)} seções detectadas.")

        # Salva como JSONL
        records = []
        for i, chunk in enumerate(chunks, 1):
            path = f"shell/bash/{chunk['section_id']}"
            title = f"Bash {chunk['section_id']}: {chunk['title']}"
            content = chunk['content']
            keywords = self._extract_keywords(chunk['title'], content)

            records.append({
            "path": path,
            "title": title,
            "content": content,
            "keywords": keywords,
            "tags": json.dumps(chunk.get('tags', []), ensure_ascii=False),  # ✅ JSON string
            "difficulty": self._classify_difficulty(content),
            "related_paths": json.dumps([], ensure_ascii=False)  # ✅ JSON string
            })

            print(f"  ✔ [OK] {chunk['section_id']} – {chunk['title'][:40]}... ({len(content)} bytes)")

        # Salva JSONL
        with open(self.output_path, 'w', encoding='utf-8') as f:
            for record in records:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')

        print(f"\n[*] Total: {len(records)} seções do manual Bash.")
        print(f"[*] Arquivo salvo: {self.output_path}")

        return self.output_path

    def _chunk_manual(self, html: str) -> List[Dict[str, Any]]:
        """
        Divide o HTML em chunks por seções.
        Suporta múltiplos formatos de HTML do Bash Manual.
        """
        soup = BeautifulSoup(html, 'html.parser')
        chunks = []
        
        # ESTRATÉGIA 1: Headers numerados (formato gnu.org)
        headers = soup.find_all(['h1', 'h2', 'h3', 'h4'])
        for i, header in enumerate(headers):
            text = header.get_text(strip=True)
            if len(text) < 3:
                continue
            
            # Match para padrões como "1.", "1.1.", "2.3.4."
            match = re.match(r'^(\d+(?:\.\d+)*)', text)
            if match:
                section_num = match.group(1)
                title = text[len(section_num):].strip()
                
                # Coletar conteúdo até o próximo header
                content_parts = []
                next_header = headers[i + 1] if i + 1 < len(headers) else None
                
                current = header.next_sibling
                while current and current != next_header:
                    if hasattr(current, 'name'):
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table']:
                            content_parts.append(str(current))
                        elif current.name in ['h1', 'h2', 'h3', 'h4']:
                            break
                    current = current.next_sibling
                
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                
                if len(content_md) < 100:
                    continue
                
                chunks.append({
                    'section_id': section_num,
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        
        # Se não encontrou nada, tentar ESTRATÉGIA 2: anchors SEC* (formato case.edu)
        if not chunks:
            print("[*] Estratégia 1 falhou, tentando anchors SEC*...")
            anchors = soup.find_all('a', id=True)
            sec_anchors = [a for a in anchors if re.match(r'^SEC\d+', a.get('id', ''))]
            
            for i, anchor in enumerate(sec_anchors):
                sec_id = anchor.get('id')
                section_num = sec_id.replace('SEC', '')
                
                # Título é o próximo elemento de texto
                title_elem = anchor.find_next(['h1', 'h2', 'h3', 'h4', 'strong', 'b'])
                title = title_elem.get_text(strip=True) if title_elem else f"Section {section_num}"
                
                # Coletar conteúdo até o próximo anchor SEC*
                next_anchor = sec_anchors[i + 1] if i + 1 < len(sec_anchors) else None
                content_parts = []
                
                current = anchor.parent
                if current:
                    current = current.next_sibling
                
                while current:
                    if hasattr(current, 'name'):
                        # Parar se encontrar próximo anchor SEC*
                        if current.name == 'a' and current.get('id', '').startswith('SEC'):
                            break
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table', 'div']:
                            content_parts.append(str(current))
                    current = current.next_sibling
                
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                
                if len(content_md) < 100:
                    continue
                
                chunks.append({
                    'section_id': section_num,
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        
        # ESTRATÉGIA 3: Fallback - dividir por H1/H2 sem numeração
        if not chunks:
            print("[*] Estratégia 2 falhou, tentando H1/H2 genéricos...")
            headers = soup.find_all(['h1', 'h2'])
            for i, header in enumerate(headers):
                title = header.get_text(strip=True)
                if len(title) < 3:
                    continue
                
                # Gerar ID baseado no título
                section_id = re.sub(r'[^\w\s]', '', title)[:30].strip().replace(' ', '_')
                
                # Coletar conteúdo
                content_parts = []
                next_header = headers[i + 1] if i + 1 < len(headers) else None
                
                current = header.next_sibling
                while current and current != next_header:
                    if hasattr(current, 'name'):
                        if current.name in ['p', 'pre', 'code', 'ul', 'ol', 'table']:
                            content_parts.append(str(current))
                        elif current.name in ['h1', 'h2']:
                            break
                    current = current.next_sibling
                
                content_html = '\n'.join(content_parts)
                content_md = self._html_to_markdown(content_html)
                
                if len(content_md) < 100:
                    continue
                
                chunks.append({
                    'section_id': section_id or f"section_{i}",
                    'title': title,
                    'content': content_md,
                    'tags': self._extract_tags(title, content_md)
                })
        
        return chunks

    def _html_to_markdown(self, html: str) -> str:
        """Converte HTML para Markdown limpo."""
        soup = BeautifulSoup(html, 'html.parser')

        # Remove scripts e styles
        for tag in soup(['script', 'style']):
            tag.decompose()

        # Converte elementos principais
        md_lines = []

        for elem in soup.find_all(['p', 'pre', 'code', 'ul', 'ol', 'li', 'table', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            if elem.name == 'p':
                text = elem.get_text(strip=True)
                if text:
                    md_lines.append(f"\n{text}\n")

            elif elem.name == 'pre':
                code = elem.get_text()
                # Detecta se é código bash
                if code.strip():
                    md_lines.append(f"\n```bash\n{code}\n```\n")

            elif elem.name == 'code':
                text = elem.get_text()
                if text and not elem.find_parent('pre'):
                    md_lines.append(f"`{text}`")

            elif elem.name == 'li':
                text = elem.get_text(strip=True)
                md_lines.append(f"- {text}")

            elif elem.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
                level = int(elem.name[1])
                text = elem.get_text(strip=True)
                md_lines.append(f"\n{'#' * level} {text}\n")

        return '\n'.join(md_lines).strip()

    def _extract_tags(self, title: str, content: str) -> List[str]:
        """Extrai tags relevantes do título e conteúdo."""
        tags = set()

        # Tags baseadas em palavras-chave do Bash
        bash_keywords = {
            'variable': ['variable', 'variables', 'assignment'],
            'expansion': ['expansion', 'parameter', 'substitution'],
            'quoting': ['quoting', 'quote', 'escape'],
            'redirection': ['redirection', 'redirect', 'pipe'],
            'command': ['command', 'builtin', 'function'],
            'control': ['control', 'flow', 'conditional', 'loop'],
            'array': ['array', 'indexed', 'associative'],
            'pattern': ['pattern', 'matching', 'glob', 'regex'],
            'signal': ['signal', 'trap', 'handler'],
            'job': ['job', 'background', 'foreground', 'suspend'],
            'history': ['history', 'expansion', 'recall'],
            'shell': ['shell', 'bash', 'sh', 'posix'],
        }

        text_lower = (title + ' ' + content[:500]).lower()

        for tag, keywords in bash_keywords.items():
            if any(kw in text_lower for kw in keywords):
                tags.add(tag)

        return list(tags)[:10]  # Limita a 10 tags

    def _classify_difficulty(self, content: str) -> str:
        """Classifica a dificuldade do conteúdo."""
        advanced_indicators = [
            'metaprogramming', 'coprocess', 'loadable builtin',
            'restricted shell', 'debugger', 'programmable completion'
        ]

        content_lower = content.lower()

        if any(indicator in content_lower for indicator in advanced_indicators):
            return 'advanced'
        elif len(content) > 10000:
            return 'intermediate'
        else:
            return 'beginner'

    def _extract_keywords(self, title: str, content: str) -> List[str]:
        """Extrai palavras-chave para indexação."""
        text = (title + ' ' + content[:1000]).lower()

        # Remove stopwords comuns
        stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to',
            'for', 'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must',
            'can', 'this', 'that', 'these', 'those', 'it', 'its'
        }

        words = re.findall(r'\b[a-z_][a-z0-9_]{2,}\b', text)
        keywords = [w for w in words if w not in stopwords]

        # Remove duplicatas mantendo ordem
        seen = set()
        unique_keywords = []
        for kw in keywords:
            if kw not in seen:
                seen.add(kw)
                unique_keywords.append(kw)

        return unique_keywords[:20]

    def _count_records(self) -> int:
        """Conta registros no arquivo JSONL existente."""
        if not self.output_path.exists():
            return 0

        with open(self.output_path, 'r', encoding='utf-8') as f:
            return sum(1 for _ in f)


if __name__ == "__main__":
    converter = BashShellConverter()
    count = converter.convert()
    print(f"\n✅ Bash converter concluído: {count} registros")
