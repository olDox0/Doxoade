# -*- coding: utf-8 -*-
# doxoade/commands/consult_systems/cmd_consult.py
"""
⚡ ZEUS — Roteador CLI do Subsistema Doxoade Consult (V25.2 Consult 2.0).

Compliance: ProDeNov 1.2.1 | PASC-6.1 | Limite < 50KB.

Novidades Consult 2.0:
    - Fase 1: flags --expand / --strict / --related no search.
    - Fase 2: comandos `graph` e `build-graph` (Grafo de Relações).
"""
from __future__ import annotations

import click
import re
import sys
import os
from pathlib import Path
from typing import List, Tuple, Dict, Type

# 🛡️ ADAPTADOR DE IMPORTAÇÃO UNIVERSAL (Hermes)
# Permite execução via 'python -m' ou diretamente pela bridge Lua.
try:
    from .consult_engine import ConsultEngine
    from .consult_renderer import ConsultRenderer
except ImportError:
    _base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if _base_dir not in sys.path:
        sys.path.insert(0, _base_dir)
    from commands.consult_systems.consult_engine import ConsultEngine
    from commands.consult_systems.consult_renderer import ConsultRenderer

# Import opcional dos motores da Fase 1/2 (degradação graciosa se ausentes)
try:
    from .query_expander import QueryExpander
except ImportError:
    QueryExpander = None

try:
    from .relation_graph import RelationGraph
    from .taxonomy_builder import TaxonomyBuilder
    from .word_tree import WordTree
except ImportError:
    RelationGraph = None
    TaxonomyBuilder = None
    WordTree = None

try:
    from doxoade.commands.telemetry_systems import ShadowMatrix as ShadowProfiler
except ImportError:
    try:
        from commands.telemetry_systems import ShadowMatrix as ShadowProfiler
    except ImportError:
        # Profiler Dummy (Fallback de Degradação Graciosa - Plano C)
        class ShadowProfiler:
            def __init__(self, *args, **kwargs): pass
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def render_hud(self): pass


def _escape_lua_str(s: str) -> str:
    """Escapa strings com segurança para serialização em tabelas Lua."""
    if not s:
        return ""
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "")
        .replace("\t", " ")
    )


def _format_modules_lua_table(query: str, results: List[Tuple[str, str]]) -> str:
    """Serializa resultados do pydoc.apropos em tabela Lua nativa para o Lite XL."""
    lines = [
        "return {",
        f'  query = "{_escape_lua_str(query)}",',
        f'  total = {len(results)},',
        "  results = {",
    ]
    for mod_name, desc in results:
        clean_desc = desc if desc else mod_name
        lines.append("    {")
        lines.append(f'      title = "{_escape_lua_str(mod_name)}",')
        lines.append(f'      path = "{_escape_lua_str(mod_name)}",')
        lines.append(f'      snippet = "{_escape_lua_str(clean_desc)}"')
        lines.append("    },")
    lines.append("  }")
    lines.append("}")
    return "\n".join(lines)


def _format_modules_markdown(query: str, results: List[Tuple[str, str]]) -> str:
    """Serializa resultados em Markdown legível."""
    lines = [
        f"# 📚 Resultados da Busca: `{query}`",
        f"> 📊 **Encontrados:** `{len(results)}` módulos disponíveis",
        "---",
        "",
    ]
    for mod_name, desc in results:
        lines.append(f"### 📦 `{mod_name}`")
        if desc:
            lines.append(f"↳ {desc}\n")
    return "\n".join(lines)


@click.group("consult", help="📖 Doxoade Consult — Consultor offline de Python, módulos locais e fontes.")
@click.option("--source", "-s", is_flag=True, help="Exibe o código fonte do objeto, se disponível.")
@click.option("--raw", "-r", is_flag=True, help="Exibe a documentação em texto puro, sem formatação Rich.")
@click.option("--shadow-prof", "-P", is_flag=True, help="🦅 Ativa o Shadow Profiler para diagnosticar gargalos da execução.")
@click.pass_context
def consult_group(ctx, source, raw, shadow_prof):
    """Grupo de comandos de consulta offline."""
    ctx.obj = {
        "source": source,
        "raw": raw,
        "shadow_prof": shadow_prof,
    }
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@consult_group.command("doc", help="Consulta a documentação exata de um módulo, classe ou função.")
@click.argument("term", type=str)
@click.pass_context
def cmd_doc(ctx, term):
    """Busca a documentação exata de um tópico Python."""
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_doc", enabled=is_prof) as profiler:
        engine = ConsultEngine()
        renderer = ConsultRenderer()

        obj = engine.resolve_object(term)
        if obj:
            doc_text = engine.get_docstring(obj)
            src_text = engine.get_source(obj) if ctx.obj.get("source") else None
            if ctx.obj.get("raw"):
                click.echo(doc_text)
                if src_text:
                    click.echo(f"\n{'='*75}\n{src_text}")
            else:
                renderer.render_doc(term, doc_text, src_text)
        else:
            results = engine.search_modules(term)
            if results:
                renderer.render_search_results(term, results)
            else:
                renderer.render_error(term, "Tópico não encontrado. Tente 'doxoade consult search --deep " + term + "'")

    if is_prof:
        profiler.render_hud()


@consult_group.command("search", help="Busca unificada por palavra-chave no FTS5.")
@click.argument("keyword", type=str)
@click.option("--deep", "-d", is_flag=True, help="Compatibilidade legada (busca profunda ativada por padrão).")
@click.option("--md", is_flag=True, help="Emite o resultado diretamente em Markdown puro para a IDE.")
@click.option("--lua", is_flag=True, help="Emite o resultado em formato de tabela Lua nativa para a IDE.")
@click.option("--output", "-o", type=click.Path(dir_okay=False, writable=True), default=None, help="Grava a saída em arquivo UTF-8.")
@click.option("--expand", "-e", is_flag=True, help="Expande a query com sinônimos e termos relacionados.")
@click.option("--strict", is_flag=True, help="Busca estrita sem expansão de query (FTS5 puro).")
@click.option("--related", "-r", is_flag=True, help="Mostra documentos relacionados após os resultados.")
@click.option("--limit", "-l", type=int, default=25, help="Número máximo de resultados (padrão: 25).")
@click.pass_context
def cmd_search(ctx, keyword, deep, md, lua, output, expand, strict, related, limit):
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_search", enabled=is_prof) as profiler:
        from .doc_indexer import DocIndexer
        from .learn_events import LearnEvents  # 🆕 Hook Pedagógico
        
        renderer = ConsultRenderer()
        indexer = DocIndexer()
        events = LearnEvents()  # 🆕 Hook Pedagógico
        
        search_term = keyword
        if expand and not strict and QueryExpander is not None:
            try:
                expander = QueryExpander()
                expanded_terms = expander.expand(keyword)
                if len(expanded_terms) > 1:
                    search_term = keyword + " " + " ".join(expanded_terms[:4])
                    click.echo(f"🔍 Query expandida: '{keyword}' → '{search_term}'\n")
            except Exception:
                search_term = keyword
                
        fts_results = indexer.search(search_term, limit=limit)
        
        # 🆕 Hook Pedagógico: Registrar a busca (NUNCA quebra o fluxo)
        try:
            from .learn_events import LearnEvents
            events = LearnEvents()
            if fts_results:
                events.record_query(keyword, len(fts_results))
        except Exception:
            pass  # Falha silenciosa - NÃO afeta a busca
        
        # 🆕 Hook Pedagógico: Registrar a busca (temporariamente desabilitado para debug)
        # TODO: Reabilitar após resolver conflito de import
        # try:
        #     from .learn_events import LearnEvents
        #     events = LearnEvents()
        #     if fts_results:
        #         events.record_query(keyword, len(fts_results))
        # except Exception as e:
        #     pass  # Falha silenciosa - não afeta a busca"
        
        related_map = {}
        if related and not md and not lua:
            try:
                graph = indexer._get_relation_graph()
                if graph is not None and graph.is_built():
                    for path, title, snippet in fts_results[:8]:
                        rel = graph.get_related_docs(path, limit=3)
                        if rel: related_map[path] = rel
            except Exception:
                related_map = {}

@consult_group.command("read", help="Exibe o conteúdo integral de um documento pelo path.")
@click.argument("doc_path", type=str)
@click.option("--output", "-o", type=click.Path(dir_okay=False, writable=True), default=None, help="Grava o resultado diretamente em arquivo UTF-8.")
def cmd_read(doc_path, output):
    from .doc_indexer import DocIndexer
    from .learn_events import LearnEvents  # 🆕 Hook Pedagógico
    
    indexer = DocIndexer()
    md_content = indexer.read_doc_as_markdown(doc_path)
    
    if md_content:
        # 🆕 Hook Pedagógico: Registrar a leitura (sem quebrar o fluxo)
        try:
            from .learn_events import LearnEvents
            events = LearnEvents()
            events.record_read(doc_path)
        except Exception:
            pass  # Falha silenciosa
        
        if output:
            out_p = Path(output)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(md_content, encoding="utf-8")
        else:
            click.echo(md_content)
    else:
        click.secho(f"Documento não localizado no banco: {doc_path}", fg="red")

@consult_group.command("index", help="🗃️ Indexa e unifica todas as fontes de documentação (CPython + Cheatsheet).")
@click.option("--force", "-f", is_flag=True, help="Força a reconstrução total da base unificada.")
@click.pass_context
def cmd_index(ctx, force):
    is_prof = ctx.obj.get("shadow_prof", False)
    with ShadowProfiler("consult_index", enabled=is_prof) as profiler:
        from .doc_indexer import DocIndexer
        indexer = DocIndexer()
        indexer.build_index(force=force)
    if is_prof:
        profiler.render_hud()


@consult_group.command("keywords", help="Lista as palavras-chave reservadas do Python.")
def cmd_keywords():
    import keyword
    renderer = ConsultRenderer()
    renderer.render_info("Palavras-chave do Python", ", ".join(keyword.kwlist))


@consult_group.command("stats", help="📊 Mostra estatísticas do banco de dados Consult.")
def cmd_stats():
    """Exibe estatísticas detalhadas do banco FTS5."""
    from .doc_indexer import DocIndexer
    from pathlib import Path
    
    indexer = DocIndexer()
    
    if not indexer.db_path.exists():
        click.secho(f"❌ Banco não encontrado: {indexer.db_path}", fg="red")
        return
    
    conn = indexer._get_db_connection(bulk_mode=False)
    try:
        cursor = conn.cursor()
        
        # Estatísticas básicas
        cursor.execute("SELECT COUNT(*) FROM docs;")
        total_docs = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM docs_fts;")
        total_fts = cursor.fetchone()[0]
        
        # Tamanho do banco
        db_size_mb = indexer.db_path.stat().st_size / (1024 * 1024)
        
        # Categorias
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM docs
            WHERE category IS NOT NULL
            GROUP BY category
            ORDER BY count DESC
            LIMIT 20;
        """)
        categories = cursor.fetchall()
        
        # Dificuldade
        cursor.execute("""
            SELECT difficulty, COUNT(*) as count
            FROM docs
            WHERE difficulty IS NOT NULL
            GROUP BY difficulty
            ORDER BY count DESC;
        """)
        difficulties = cursor.fetchall()
        
        # Cache stats
        cache_stats = indexer.get_cache_stats()
        
        # Renderiza painel
        click.echo()
        click.secho("📊 ESTATÍSTICAS DO BANCO CONSULT", fg="cyan", bold=True)
        click.echo("=" * 60)
        
        click.echo(f"\n📁 Banco: {indexer.db_path}")
        click.echo(f"💾 Tamanho: {db_size_mb:.2f} MB")
        click.echo(f"📄 Total de documentos: {total_docs:,}")
        click.echo(f"🔍 Registros FTS5: {total_fts:,}")
        
        # Cache LRU
        click.echo(f"\n🗃️  CACHE LRU:")
        click.echo(f"   • Tamanho: {cache_stats['cache_size']}/{cache_stats['cache_max']} queries")
        click.echo(f"   • Hits: {cache_stats['hits']:,}")
        click.echo(f"   • Misses: {cache_stats['misses']:,}")
        click.echo(f"   • Taxa de acerto: {cache_stats['hit_rate']:.1f}%")
        
        # Categorias
        click.echo(f"\n📂 TOP CATEGORIAS:")
        for cat, count in categories[:15]:
            click.echo(f"   • {cat}: {count:,} docs")
        
        if len(categories) > 15:
            click.echo(f"   ... e mais {len(categories) - 15} categorias")
        
        # Dificuldade
        if difficulties:
            click.echo(f"\n🎯 DIFICULDADE:")
            for diff, count in difficulties:
                click.echo(f"   • {diff}: {count:,} docs")
        
        click.echo("\n" + "=" * 60)
        
    finally:
        conn.close()


@consult_group.command("test", help="🧪 Executa testes canônicos e de carga do motor de busca.")
@click.option("--load", "-l", type=int, default=0, help="Executa teste de carga com N queries (0 = só canônicos).")
@click.option("--quiet", "-q", is_flag=True, help="Modo silencioso (só resumo final).")
def cmd_test(load: int, quiet: bool):
    """Executa suite de testes canônicos e opcionalmente teste de carga."""
    from .test_canonical_queries import run_canonical_tests, run_load_test
    
    click.echo("\n🧪 Iniciando testes do motor de busca Consult...\n")
    
    # Testes canônicos
    canonical = run_canonical_tests(verbose=not quiet)
    
    # Teste de carga (se solicitado)
    load_stats = None
    if load > 0:
        load_stats = run_load_test(num_queries=load, verbose=not quiet)
    
    # Resumo final
    click.echo("\n" + "=" * 70)
    click.secho("📊 RESUMO FINAL DOS TESTES", fg="cyan", bold=True)
    click.echo("=" * 70)
    
    pass_rate = 100 * canonical["passed"] / canonical["total"] if canonical["total"] > 0 else 0
    
    if pass_rate >= 90:
        click.secho(f"✅ Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="green")
    elif pass_rate >= 70:
        click.secho(f"⚠️  Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="yellow")
    else:
        click.secho(f"❌ Testes Canônicos: {canonical['passed']}/{canonical['total']} ({pass_rate:.1f}%)", fg="red")
    
    if load_stats:
        click.echo(f"\n🚀 Teste de Carga ({load_stats['total_queries']} queries):")
        click.echo(f"   Tempo médio: {load_stats['avg_time_ms']:.2f}ms")
        click.echo(f"   P95: {load_stats['p95_time_ms']:.2f}ms")
    
    click.echo("=" * 70 + "\n")


@consult_group.command("symbols", help="Lista os símbolos especiais do Python.")
def cmd_symbols():
    import pydoc
    renderer = ConsultRenderer()
    try:
        symbols_text = pydoc.render_doc("symbols", renderer=pydoc.plaintext)
        renderer.render_doc("Símbolos Python", symbols_text)
    except Exception:
        renderer.render_error("symbols", "Não foi possível carregar a lista de símbolos via pydoc.")

@consult_group.command("map", help="🗺️ Mostra índice navegável de documentos por categoria.")
@click.argument("prefix", type=str, required=False, default="")
@click.option("--limit", "-l", type=int, default=100, help="Máximo de documentos a listar.")
@click.pass_context
def cmd_map(ctx, prefix: str, limit: int):
    """Mostra índice navegável de documentos por categoria/prefixo."""
    from .doc_indexer import DocIndexer

    indexer = DocIndexer()
    docs = indexer.list_docs_by_prefix(prefix, limit=limit)

    if not docs:
        click.secho(f"❌ Nenhum documento encontrado para prefixo: '{prefix}'", fg="red")
        return

    click.echo(f"\n🗺️  Índice de Documentos ({len(docs)} itens):\n")

    # Agrupa por categoria raiz
    categories = {}
    for path, title in docs:
        root = path.split('/')[0] if '/' in path else 'root'
        if root not in categories:
            categories[root] = []
        categories[root].append((path, title))

    # Renderiza por categoria
    for category in sorted(categories.keys()):
        items = categories[category]
        click.secho(f"📂 {category}/", fg="cyan", bold=True)

        for path, title in items[:20]:  # Limita a 20 por categoria
            # Remove o prefixo da categoria para exibição
            display_path = path.replace(f"{category}/", "", 1)
            click.echo(f"   • {display_path}")
            if title:
                click.echo(f"     └─ {title}")

        if len(items) > 20:
            click.echo(f"   ... e mais {len(items) - 20} documentos")

        click.echo()

    click.echo(f"💡 Use: doxoade consult map <categoria> para navegar")
    click.echo(f"   Ex: doxoade consult map lua/5.4")
    click.echo(f"   Ex: doxoade consult map python/peps")

# ═══════════════════════════════════════════════════════════════════════
# 🕸️ FASE 2 — GRAFO DE RELAÇÕES (Algoritmo de Suporte, zero IA)
# ═══════════════════════════════════════════════════════════════════════

@consult_group.command("graph", help="🕸️ Mostra o grafo de relações de um termo ou documento.")
@click.argument("term", type=str)
@click.option("--terms", "-t", is_flag=True, help="Mostra termos relacionados (co-ocorrência).")
@click.option("--docs", "-d", is_flag=True, help="Mostra documentos similares (Jaccard).")
@click.option("--taxonomy", is_flag=True, help="Mostra posição na taxonomia.")
@click.option("--limit", "-l", type=int, default=10, help="Número máximo de resultados.")
def cmd_graph(term, terms, docs, taxonomy, limit):
    """Mostra relações de um termo ou documento no grafo (Fase 2)."""
    if RelationGraph is None:
        click.secho("❌ Motor de grafo indisponível (Fase 2).", fg="red")
        return

    # Se nenhuma flag foi passada, mostra tudo
    if not (terms or docs or taxonomy):
        terms = docs = taxonomy = True

    click.echo(f"\n🕸️  Grafo de Relações para: '{term}'\n")

    graph = RelationGraph()
    if not graph.is_built():
        click.secho(
            "⚠️  Grafo ainda não foi construído.\n"
            "   Rode: doxoade consult build-graph",
            fg="yellow"
        )
        return

    # 1. Termos relacionados (co-ocorrência)
    if terms:
        click.echo("📊 Termos Relacionados (Co-ocorrência):")
        related_terms = graph.get_related_terms(term, limit=limit)
        if related_terms:
            for rel_term, weight in related_terms:
                click.echo(f"   • {rel_term} (peso {weight})")
        else:
            click.echo("   Nenhum termo relacionado encontrado.")
        click.echo()

    # 2. Documentos similares (Jaccard)
    if docs:
        click.echo("📄 Documentos Similares (Jaccard):")
        related_docs = graph.get_related_docs(term, limit=limit)

        # Se não achou como path exato, tenta busca parcial no banco FTS5
        if not related_docs:
            from .doc_indexer import DocIndexer
            indexer = DocIndexer()
            conn = indexer._get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT path FROM docs WHERE path LIKE ? LIMIT 1",
                    (f"%{term}%",)
                )
                row = cursor.fetchone()
                if row:
                    related_docs = graph.get_related_docs(row[0], limit=limit)
            except Exception:
                pass
            finally:
                conn.close()

        if related_docs:
            for path, sim in related_docs:
                click.echo(f"   • {path} (Jaccard {sim:.3f})")
        else:
            click.echo("   Nenhum documento similar encontrado.")
        click.echo()

    # 3. Posição na taxonomia
    if taxonomy:
        click.echo("🌳 Posição na Taxonomia:")
        if TaxonomyBuilder is None:
            click.echo("   Taxonomia indisponível.")
        else:
            from .doc_indexer import DocIndexer
            indexer = DocIndexer()
            conn = indexer._get_db_connection()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT path FROM docs WHERE path LIKE ? LIMIT 1",
                    (f"%{term}%",)
                )
                row = cursor.fetchone()
                if row:
                    path = row[0]
                    tax_builder = TaxonomyBuilder()
                    # Reconstrói taxonomia em memória a partir do banco
                    cursor.execute("SELECT path FROM docs;")
                    all_paths = [r[0] for r in cursor.fetchall() if r[0]]
                    tax_builder.build_taxonomy(all_paths)

                    hierarchy = tax_builder.get_hierarchy(path)
                    siblings = tax_builder.get_siblings(path)
                    children = tax_builder.get_children(path)

                    click.echo(f"   Path: {path}")
                    click.echo(f"   Hierarquia: {' → '.join(hierarchy)}")
                    if siblings:
                        click.echo(f"   Irmãos: {', '.join(siblings[:10])}")
                    if children:
                        click.echo(f"   Filhos: {', '.join(children[:10])}")
                else:
                    click.echo("   Path não encontrado.")
            except Exception:
                click.echo("   Erro ao consultar taxonomia.")
            finally:
                conn.close()
        click.echo()


@consult_group.command("build-graph", help="🔨 Constrói o grafo de relações (Fase 2).")
@click.option("--min-similarity", "-s", type=float, default=0.12,
              help="Limiar mínimo de similaridade Jaccard (padrão: 0.12).")
@click.option("--quiet", "-q", is_flag=True, help="Não imprime progresso.")
def cmd_build_graph(min_similarity, quiet):
    """Constrói o grafo de relações completo (Fase 2)."""
    try:
        from .build_graph import build_all_graphs
    except ImportError:
        click.secho("❌ build_graph.py não encontrado.", fg="red")
        return

    stats = build_all_graphs(min_similarity=min_similarity, verbose=not quiet)
    if not quiet:
        click.echo(f"\n✅ Build concluído em {stats['total_time_ms']:.0f}ms")


# ═══════════════════════════════════════════════════════════════════════
# ─── REGISTRY DE CONVERTERS ─────────────────────────────────────────────
# ═══════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════
# 🗺️ ÍNDICE NAVEGÁVEL (mapa de categorias para o dev se orientar)
# ═══════════════════════════════════════════════════════════════════════

@consult_group.command("map", help="🗺️ Índice navegável da base de conhecimento (mapa de categorias).")
@click.argument("path", type=str, default="", required=False)
@click.option("--docs", "-d", is_flag=True, help="Lista todos os documentos do prefixo.")
@click.option("--tree", "-t", is_flag=True, help="Renderiza a árvore de categorias.")
@click.option("--depth", type=int, default=2, help="Profundidade da árvore (com --tree).")
@click.option("--limit", "-l", type=int, default=60, help="Máximo de itens a listar.")
def cmd_map(path, docs, tree, depth, limit):
    """Índice navegável — mapa de categorias para o dev se orientar."""
    from .doc_indexer import DocIndexer
    from .taxonomy_builder import TaxonomyBuilder

    indexer = DocIndexer()

    # Carrega todos os paths do banco
    conn = indexer._get_db_connection(bulk_mode=False)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT path FROM docs;")
        all_paths = [r[0] for r in cursor.fetchall() if r[0]]
    finally:
        conn.close()

    if not all_paths:
        click.secho("❌ Base vazia. Rode: doxoade consult ingest all", fg="red")
        return

    tax = TaxonomyBuilder(filter_noise=True)
    tax.build_taxonomy(all_paths)

    # Normaliza path
    path = (path or "").strip().strip("/")
    display_path = path if path else "(raiz)"

    # ── Modo árvore completa ────────────────────────────────
    if tree:
        click.echo(f"\n🌳 Árvore da Base de Conhecimento ({len(all_paths)} documentos)\n")
        click.echo(tax.render_tree(max_depth=depth))
        click.echo("\n💡 Use: doxoade consult map <categoria>  para navegar")
        return

    # ── Se path é um documento exato (folha), sugere read ───
    if path and path in tax._all_paths_set and not tax.get_children(path):
        click.echo(f"\n🗺️  '{path}' é um documento (folha).")
        click.echo(f"   Para ler:     doxoade consult read {path}")
        click.echo(f"   Para irmãos:  doxoade consult map {tax._extract_parent(path)}")
        return

    # ── Modo listagem de documentos (--docs) ────────────────
    if docs:
        doc_list = indexer.list_docs_by_prefix(path, limit=limit)
        click.echo(f"\n🗺️  MAPA: {display_path} — {len(doc_list)} documentos listados\n")
        for doc_path, title in doc_list:
            click.echo(f"  • {click.style(doc_path, fg='cyan')}  —  {title or '(sem título)'}")
        if len(doc_list) >= limit:
            click.echo(f"  ... (use --limit <n> para ver mais)")
        return

    # ── Modo drill-down (padrão) ────────────────────────────
    summary = tax.get_node_summary(path)
    click.echo(f"\n🗺️  MAPA: {display_path}  —  {summary['total_docs']} documentos\n")

    if summary["subcategories"]:
        click.echo("  📂 Subcategorias:")
        for sub_path in sorted(summary["subcategories"].keys()):
            count = summary["subcategories"][sub_path]
            name = sub_path.rsplit("/", 1)[-1]
            click.echo(
                click.style(f"     {name}", fg="cyan", bold=True)
                + click.style(f"   ({count} docs)", fg="white", dim=True)
            )
        click.echo()

    if summary["documents"]:
        click.echo("  📄 Documentos:")
        # Busca títulos no banco para enriquecer a listagem
        doc_titles = {}
        conn = indexer._get_db_connection(bulk_mode=False)
        try:
            cursor = conn.cursor()
            for doc_path in summary["documents"][:limit]:
                cursor.execute(
                    "SELECT title FROM docs WHERE path = ? LIMIT 1;", (doc_path,)
                )
                row = cursor.fetchone()
                if row and row[0]:
                    doc_titles[doc_path] = row[0]
        finally:
            conn.close()

        for doc_path in summary["documents"][:limit]:
            name = doc_path.rsplit("/", 1)[-1]
            title = doc_titles.get(doc_path)
            if title:
                click.echo(f"     • {click.style(name, fg='green')}  —  {title}")
            else:
                click.echo(f"     • {click.style(name, fg='green')}")
        if len(summary["documents"]) > limit:
            click.echo(f"     ... e mais {len(summary['documents']) - limit}")
        click.echo()

    if not summary["subcategories"] and not summary["documents"]:
        click.echo("  (categoria vazia ou não encontrada)\n")

    # Dicas de navegação contextual
    click.echo("  💡 Navegação:")
    if path:
        parent = tax._extract_parent(path)
        parent_cmd = f"doxoade consult map {parent}" if parent else "doxoade consult map"
        click.echo(f"     ⬆  Subir:     {parent_cmd}")
    if summary["subcategories"]:
        first_sub = sorted(summary["subcategories"].keys())[0]
        click.echo(f"     ⬇  Descer:    doxoade consult map {first_sub}")
    click.echo(f"     📄 Listar:    doxoade consult map {path + ' ' if path else ''}--docs")
    click.echo(f"     🌳 Árvore:    doxoade consult map --tree")
    click.echo()


def _get_converter_registry() -> Dict[str, str]:
    return {
        "cheatsheet":     "doxoade.commands.consult_systems.cheatsheet_converter:CheatsheetConverter",
        "byte_of_python": "doxoade.commands.consult_systems.converters.byte_of_python_converter:ByteOfPythonConverter",
        "30days":         "doxoade.commands.consult_systems.converters.thirty_days_converter:ThirtyDaysConverter",
        "py4e":           "doxoade.commands.consult_systems.converters.py4e_converter:Py4eConverter",
        "the_algorithms": "doxoade.commands.consult_systems.converters.the_algorithms_converter:TheAlgorithmsConverter",
        "automate":       "doxoade.commands.consult_systems.converters.automate_boring_stuff_converter:AutomateBoringStuffConverter",
        "peps":           "doxoade.commands.consult_systems.converters.peps_converter:PepsConverter",
        "cosmic":         "doxoade.commands.consult_systems.converters.cosmic_python_converter:CosmicPythonConverter",
        "patterns":       "doxoade.commands.consult_systems.converters.design_patterns_converter:DesignPatternsConverter",
        "typeshed":       "doxoade.commands.consult_systems.converters.typeshed_converter:TypeshedConverter",
        "automation":     "doxoade.commands.consult_systems.converters.click_rich_pytest_converter:ClickRichPytestConverter",
        "git":            "doxoade.commands.consult_systems.converters.git_github_converter:GitGithubConverter",
        "30seconds":      "doxoade.commands.consult_systems.converters.thirty_seconds_converter:ThirtySecondsConverter",
        "ecosystem":      "doxoade.commands.consult_systems.converters.devdocs_bridge_converter:DevDocsBridgeConverter",
        "lua":            "doxoade.commands.consult_systems.converters.lua_reference_converter:LuaReferenceConverter",
        "bash":           "doxoade.commands.consult_systems.converters.bash_shell_converter:BashShellConverter",
        "bucket_a_errors":"doxoade.commands.consult_systems.converters.bucket_a_classic_errors_converter:BucketAClassicErrorsConverter",
    }


def _resolve_converter(name: str):
    """Importa o converter só no momento do uso."""
    from importlib import import_module
    path = _get_converter_registry()[name]
    mod_path, cls_name = path.split(":")
    mod = import_module(mod_path)
    return getattr(mod, cls_name)


def _ingest_one(name: str, converter) -> int:
    from .canonical_db import CanonicalDB
    click.secho(f"\n▶ [{name}] Executando converter...", fg="cyan", bold=True)
    try:
        canonical_file = converter.convert()
    except Exception as e:
        click.secho(f"  ✖ [{name}] Falha no converter: {e}", fg="red")
        return 0

    if not canonical_file or not canonical_file.exists():
        click.secho(f"  ✖ [{name}] Converter não produziu arquivo canônico.", fg="red")
        return 0

    db = CanonicalDB()
    count = db.ingest_jsonl(canonical_file)
    click.secho(f"  ✔ [{name}] {count} registros indexados no Hades.", fg="green")
    return count


@consult_group.command("ingest", help="📥 Indexa datasets canônicos normalizados.")
@click.argument("source", type=str, default="cheatsheet")
@click.option("--limit", "-l", type=int, default=0,
              help="Limita o nº de registros por fonte (0 = sem limite).")
@click.pass_context
def cmd_ingest(ctx, source: str, limit: int):
    is_prof = ctx.obj.get("shadow_prof", False) if ctx.obj else False
    registry = _get_converter_registry()
    if source == "all":
        targets = list(registry.keys())
    elif source in registry:
        targets = [source]
    else:
        available = ", ".join(sorted(registry.keys())) + ", all"
        click.secho(
            f"❌ Fonte '{source}' não reconhecida.\n"
            f"   Opções: {available}",
            fg="red"
        )
        return

    total = 0
    with ShadowProfiler("consult_ingest", enabled=is_prof) as profiler:
        for name in targets:
            try:
                converter = _resolve_converter(name)()
            except Exception as e:
                click.secho(f"  ✖ [{name}] Falha no import: {e}", fg="red")
                continue
            total += _ingest_one(name, converter)

        click.secho(
            f"\n✔ [HADES] Ingestão concluída: {total} registros totais "
            f"de {len(targets)} fonte(s).",
            fg="green", bold=True
        )
        if is_prof:
            profiler.render_hud()


# ═══════════════════════════════════════════════════════════════════════════════
# COMANDOS PEDAGÓGICOS (Fase 0 — Placeholders)
# ═══════════════════════════════════════════════════════════════════════════════

@consult_group.command("audit", help="🔍 Auditoria do acervo (divergência, ilhas, blobs). [Fase 1]")
@click.option("--divergence", "-d", is_flag=True, help="Mostra divergências path vs difficulty.")
@click.option("--islands", "-i", is_flag=True, help="Mostra documentos isolados (ilhas).")
@click.option("--blob", "-b", is_flag=True, help="Mostra documentos gigantes (> 8KB).")
@click.option("--full", "-f", is_flag=True, help="Executa auditoria completa.")
def cmd_audit(divergence, islands, blob, full):
    """Auditoria do acervo FTS5 — detecta problemas de qualidade."""
    try:
        from .learn_cli import cmd_audit as _cmd_audit
        _cmd_audit(divergence, islands, blob, full)
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")


@consult_group.command("where", help="📍 Mostra o estado atual do aprendiz. [Fase 2]")
def cmd_where():
    """Mostra via, nível e nós concluídos pelo aprendiz."""
    try:
        from .learn_cli import cmd_where as _cmd_where
        _cmd_where()
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")


@consult_group.command("next", help="➡️ Sugere próximos nós elegíveis. [Fase 2]")
@click.option("--limit", "-l", type=int, default=5, help="Máximo de nós a sugerir.")
def cmd_next(limit):
    """Sugere próximos nós pedagógicos baseado no estado atual."""
    try:
        from .learn_cli import cmd_next as _cmd_next
        _cmd_next(limit)
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")


@consult_group.command("node", help="📄 Mostra detalhes de um nó pedagógico. [Fase 1]")
@click.argument("node_id", type=str)
@click.option("--docs", "-d", is_flag=True, help="Lista documentos associados.")
@click.option("--tree", "-t", is_flag=True, help="Mostra sub-árvore do nó.")
def cmd_node(node_id, docs, tree):
    """Mostra metadados, documentos e sub-árvore de um nó pedagógico."""
    try:
        from .learn_cli import cmd_node as _cmd_node
        _cmd_node(node_id, docs, tree)
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")


@consult_group.command("activity", help="📊 Mostra timeline de atividade do aprendiz. [Fase 3]")
@click.option("--days", "-d", type=int, default=7, help="Número de dias (padrão: 7).")
def cmd_activity(days):
    """Mostra timeline de atividade dos últimos N dias."""
    try:
        from .learn_cli import cmd_activity as _cmd_activity
        _cmd_activity(days)
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")


@consult_group.command("complete", help="✅ Marca um nó pedagógico como concluído.")
@click.argument("node_id", type=str)
def cmd_complete(node_id):
    """Registra que o dev completou um nó pedagógico."""
    try:
        from .learn_cli import cmd_complete as _cmd_complete
        _cmd_complete(node_id)
    except NotImplementedError as e:
        click.secho(f"⚠️  Comando pedagógico ainda não implementado: {e}", fg="yellow")
    except ImportError as e:
        click.secho(f"❌ Erro ao importar learn_cli: {e}", fg="red")

