{
  "nexus_intelligence_report": {
    "version": "2026.Chief.v2",
    "generated_at": "2026-11-29T19:25:55.680577+00:00",
    "target_project": "doxoade",
    "token_optimization": "DISABLED",
    "focus_applied": "NONE",
    "no_docstrings": false
  },
  "god_glossary": {
    "Zeus": "⚡ Kernel / Orquestrador / Root. Controla permissões e roteamento (CLI, __main__).",
    "Hera": "🦚 Consistência / Contratos / Estado. Mantém a integridade de dados inter-sistemas.",
    "Poseidon": "🌊 Streams / I/O / Caos controlável. Lida com I/O de arquivos e redes.",
    "Hades": "💀 Persistência / Arquivamento. Armazena histórico e logs profundos (banco de dados, cache).",
    "Atena": "🦉 Estratégia / Arquitetura. Define design patterns e lógica de análise profunda.",
    "Ares": "⚔️ Força Bruta / Hack. Ofensiva, scripts rígidos e de execução agressiva (segurança, check).",
    "Apolo": "☀️ Ordem / Código Limpo. Responsável por UI/UX clara no terminal (display, telemetry).",
    "Ártemis": "🏹 Ferramentas Autônomas. Espírito original do Doxoade, independência e precisão.",
    "Hefesto": "🔨 Construção / Engenharia. Build systems, compilação C/Cython (Vulcan).",
    "Hermes": "🪽 Comunicação. APIs, bridges inter-sistemas (integração, middlewares).",
    "Dionísio": "🍷 Caos Criativo. Prototipagem, laboratórios de experimentação, documentação.",
    "Rá": "☀️ Loop Principal. Fonte de energia, clock do sistema.",
    "Osíris": "🌱 Persistência e Renascimento. Snapshots e recovery.",
    "Ísis": "✨ Integração. Magia de juntar partes quebradas (Middlewares).",
    "Hórus": "🦅 Observabilidade. O olho que tudo vê (Telemetria, Chronos).",
    "Ma'at": "⚖️ Ordem e Invariantes. O que nunca pode quebrar (Asserções, auditoria).",
    "Anúbis": "🐺 Validação e Auditoria. O juiz que decide o que passa ou morre (check, security).",
    "Thoth": "📖 Linguagem e Lógica. AST Parsers, Inteligência Simbólica.",
    "Set": "🏜️ Entropia. Falhas esperadas, inputs maliciosos. O sistema maduro espera por Set.",
    "Vulcan": "🔥 Metalurgia Nativa. Compilação C/Cython de alta performance."
  },
  "economic_summary": {
    "total_files_scanned": 12,
    "total_files_in_report": 12,
    "god_distribution_in_report": {
      "Anúbis": 5,
      "Dionísio": 2,
      "Zeus": 2,
      "Poseidon": 2,
      "Hades": 1
    },
    "average_complexity_in_report": 38.5,
    "total_debt_tags_in_report": 0,
    "total_mpot_violations_in_report": 13
  },
  "codebase_map": [
    {
      "path": "doxoade/commands/intelligence_systems/blitz_updates.md",
      "size": 21636,
      "god_assignment": "Anúbis",
      "status": "corrupt",
      "complexity": 0,
      "truncation_reason": "Unmatched ']'",
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/graph_builder.py",
      "size": 9834,
      "god_assignment": "Dionísio",
      "status": "stable",
      "classes": [],
      "functions": [
        {
          "name": "get_module_path",
          "docstring": "Converte caminho físico (abs ou rel) em caminho de módulo Python."
        },
        {
          "name": "extract_imports",
          "docstring": "Extrai imports via AST. Retorna set de strings de módulo."
        },
        {
          "name": "build_project_graph",
          "docstring": "Constrói o mapa de módulos e dependências AST do projeto."
        },
        {
          "name": "build_text_index",
          "docstring": "Cria um índice reverso de texto para achar dependências 'ocultas'"
        },
        {
          "name": "resolve_import",
          "docstring": "Tenta resolver uma string de import para um arquivo físico (rel)."
        },
        {
          "name": "get_graph_neighbors",
          "docstring": "Executa BFS para achar arquivos adjacentes até a profundidade desejada."
        }
      ],
      "complexity": 49,
      "mpot_4_violations": 1,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence.py",
      "size": 45476,
      "god_assignment": "Zeus",
      "status": "stable",
      "classes": [
        "IntelligenceGroup"
      ],
      "functions": [
        {
          "name": "_md_fence",
          "docstring": "Fence maior que qualquer run de crases do source (evita quebra em .md)."
        },
        {
          "name": "_md_path",
          "docstring": ""
        },
        {
          "name": "intelligence",
          "docstring": "Módulo de Inteligência Topológica (v95.6 - Qwen Ready)."
        },
        {
          "name": "_run_dossier_scan",
          "docstring": ""
        },
        {
          "name": "_save_report",
          "docstring": ""
        },
        {
          "name": "_calculate_distribution",
          "docstring": ""
        },
        {
          "name": "_save_md_report",
          "docstring": ""
        },
        {
          "name": "_save_llm_report",
          "docstring": "Traduz o JSON arquitetural para um formato XML bem indentado e legível (PASC 11.0)."
        },
        {
          "name": "_run_analyze_coverage",
          "docstring": "Auditoria de Cobertura: Blacklist, Extensões e Integridade de Parsing (Nexus Scan)."
        },
        {
          "name": "_strip_ansi",
          "docstring": ""
        },
        {
          "name": "_clean_type",
          "docstring": ""
        },
        {
          "name": "_extract_examples",
          "docstring": ""
        },
        {
          "name": "_cmd_to_xml",
          "docstring": "Converte um comando Click diretamente em XML compacto (sem dict intermediário)."
        },
        {
          "name": "generate_manifest",
          "docstring": "Gera o manifesto XML compacto e salva automaticamente com blindagem de I/O."
        },
        {
          "name": "parse_args",
          "docstring": ""
        },
        {
          "name": "_is_self_output",
          "docstring": ""
        }
      ],
      "complexity": 145,
      "mpot_4_violations": 5,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_audit.py",
      "size": 15608,
      "god_assignment": "Zeus",
      "status": "stable",
      "classes": [],
      "functions": [
        {
          "name": "_parse_dossier_md",
          "docstring": "Parser de dossiê Markdown (formato v97+)."
        },
        {
          "name": "_parse_dossier",
          "docstring": ""
        },
        {
          "name": "_classify_diff",
          "docstring": "v1.1 — Classifica as diferenças de um diff unified."
        },
        {
          "name": "_diff_literal",
          "docstring": "Unified diff entre CDATA cru do XML e conteúdo do arquivo em disco."
        },
        {
          "name": "_render_report",
          "docstring": ""
        },
        {
          "name": "audit",
          "docstring": "Compara o CDATA do dossiê XML com o arquivo original no disco."
        },
        {
          "name": "_emit_exit_code",
          "docstring": "v1.1 — Exit 1 se:"
        },
        {
          "name": "_norm_lines",
          "docstring": ""
        }
      ],
      "complexity": 60,
      "mpot_4_violations": 2,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_css.py",
      "size": 1452,
      "god_assignment": "Anúbis",
      "status": "stable",
      "classes": [
        "CSSSemanticAnalyzer"
      ],
      "functions": [
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        }
      ],
      "complexity": 0,
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_engine.py",
      "size": 12400,
      "god_assignment": "Dionísio",
      "status": "stable",
      "classes": [],
      "functions": [
        {
          "name": "analyze_file_chief",
          "docstring": "Motor de Scan Nexus v100.1 com suporte a exclusão de docstrings (-nd)."
        },
        {
          "name": "_get_safe_backups",
          "docstring": "Localiza os backups mais recentes dentro da zona de segurança (Janela Ma'at)."
        },
        {
          "name": "_perform_triple_diff",
          "docstring": "Compara o código atual com até 3 backups (Protocolo Osíris)."
        },
        {
          "name": "_analyze_layer",
          "docstring": "Analisa uma única camada de backup contra o código atual."
        }
      ],
      "complexity": 35,
      "mpot_4_violations": 1,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_js.py",
      "size": 2261,
      "god_assignment": "Anúbis",
      "status": "stable",
      "classes": [
        "JSSemanticAnalyzer"
      ],
      "functions": [
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        }
      ],
      "complexity": 0,
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_lua.py",
      "size": 2968,
      "god_assignment": "Anúbis",
      "status": "stable",
      "classes": [
        "LuaSemanticAnalyzer"
      ],
      "functions": [
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        }
      ],
      "complexity": 1,
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_lua_truncation.py",
      "size": 3213,
      "god_assignment": "Poseidon",
      "status": "stable",
      "classes": [],
      "functions": [
        {
          "name": "_clean_lua",
          "docstring": ""
        },
        {
          "name": "_has_unclosed_long_bracket",
          "docstring": "Detecta [[ ou [==[ sem fechamento correspondente (truncamento clássico)."
        },
        {
          "name": "analyze_lua_integrity",
          "docstring": "Retorna dict compatível com TruncationChecker:"
        }
      ],
      "complexity": 10,
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_truncation.py",
      "size": 3628,
      "god_assignment": "Poseidon",
      "status": "stable",
      "classes": [
        "TruncationChecker"
      ],
      "functions": [
        {
          "name": "verify_dossier_integrity",
          "docstring": "Verifica se o XML/JSON gerado não foi truncado no disco."
        },
        {
          "name": "check_python",
          "docstring": ""
        },
        {
          "name": "check_lua",
          "docstring": ""
        },
        {
          "name": "check_c_cpp",
          "docstring": ""
        },
        {
          "name": "analyze",
          "docstring": ""
        }
      ],
      "complexity": 15,
      "mpot_4_violations": 0,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/intelligence_utils.py",
      "size": 44125,
      "god_assignment": "Hades",
      "status": "stable",
      "classes": [
        "VariableOptimizer",
        "ChiefInsightVisitor",
        "SemanticAnalyzer",
        "NexusThothMapper",
        "CSemanticAnalyzer",
        "_HTMLStatsParser",
        "HTMLSemanticAnalyzer",
        "TOMLSemanticAnalyzer",
        "MDSemanticAnalyzer",
        "AssemblySemanticAnalyzer",
        "JSONSemanticAnalyzer",
        "TXTSemanticAnalyzer"
      ],
      "functions": [
        {
          "name": "compact_python_imports",
          "docstring": "Concatena declarações consecutivas de 'import' com a mesma indentação em uma linha única."
        },
        {
          "name": "inline_single_statement_blocks",
          "docstring": "Concatena blocos de instrução única diretamente após ':' na mesma linha."
        },
        {
          "name": "strip_py_docstrings",
          "docstring": "Remove cirurgicamente docstrings de módulos, classes e funções."
        },
        {
          "name": "minify_code",
          "docstring": "Pipeline de Minificação PASC-11 (Token Saver)."
        },
        {
          "name": "get_ignore_spec",
          "docstring": "Carrega especificações de ignorar do intelligence.toml ou defaults. "
        },
        {
          "name": "minify_dict_keys",
          "docstring": "Minifica chaves de dicionário recursivamente se ativo."
        },
        {
          "name": "analyze_document",
          "docstring": "Extrai dados ricos de documentação (PASC 3.2 / 8.3)."
        },
        {
          "name": "find_debt_tags",
          "docstring": ""
        },
        {
          "name": "_print_forensic",
          "docstring": ""
        },
        {
          "name": "get_god_glossary",
          "docstring": "Retorna o glossário de arquétipos de engenharia (God Assignment)."
        },
        {
          "name": "get_indent",
          "docstring": ""
        },
        {
          "name": "has_balanced_delimiters",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_collect_globals",
          "docstring": "B8: nomes de módulo (imports, defs, classes, assigns) são contrato."
        },
        {
          "name": "_infer_type",
          "docstring": ""
        },
        {
          "name": "_own_scope",
          "docstring": "B7: percorre o corpo sem entrar em escopos aninhados."
        },
        {
          "name": "visit_FunctionDef",
          "docstring": ""
        },
        {
          "name": "_generate_short_name",
          "docstring": "Gera nome curto baseado no tipo (D2 — 2.c)."
        },
        {
          "name": "visit_FunctionDef",
          "docstring": "Visita funções e coleta variáveis locais."
        },
        {
          "name": "get_report",
          "docstring": "Retorna relatório de candidatos."
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_detect_io_calls",
          "docstring": "Rastreia chamadas de IO dentro da função (PASC 8.2)."
        },
        {
          "name": "_analyze_func",
          "docstring": ""
        },
        {
          "name": "visit_FunctionDef",
          "docstring": ""
        },
        {
          "name": "visit_AsyncFunctionDef",
          "docstring": ""
        },
        {
          "name": "visit_ClassDef",
          "docstring": ""
        },
        {
          "name": "visit_Import",
          "docstring": ""
        },
        {
          "name": "visit_ImportFrom",
          "docstring": ""
        },
        {
          "name": "_sort_import",
          "docstring": "Separa stdlib de externos (PASC 6.1)."
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "get_map",
          "docstring": ""
        },
        {
          "name": "_infer_role",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": "Retorna um mapa simplificado da 'alma' do arquivo."
        },
        {
          "name": "get_docstrings",
          "docstring": ""
        },
        {
          "name": "identify",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": "Retorna um mapa simplificado da 'alma' do arquivo C/C++."
        },
        {
          "name": "get_docstrings",
          "docstring": "Extração simplificada de blocos de comentários."
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "handle_starttag",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        },
        {
          "name": "__init__",
          "docstring": ""
        },
        {
          "name": "_parse",
          "docstring": ""
        },
        {
          "name": "get_summary",
          "docstring": ""
        }
      ],
      "complexity": 126,
      "mpot_4_violations": 3,
      "debt_tags": []
    },
    {
      "path": "doxoade/commands/intelligence_systems/recovery_engine.py",
      "size": 4894,
      "god_assignment": "Anúbis",
      "status": "stable",
      "classes": [],
      "functions": [
        {
          "name": "run_recovery_mission",
          "docstring": "Resgate Lazarus v3.0: Varredura Total e Aproximação Máxima."
        }
      ],
      "complexity": 21,
      "mpot_4_violations": 1,
      "debt_tags": []
    }
  ]
}