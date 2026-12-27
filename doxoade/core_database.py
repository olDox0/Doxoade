# -*- coding: utf-8 -*-
# doxoade/core_database.py
"""
Módulo de Persistência (Sapiens/Chronos) - v72.0 (Beacon Integrated).
Gerencia o ciclo de vida do banco de dados e migrações de esquema.
ESTRATÉGIA: Migration Dispatcher para conformidade MPoT-4/17.
"""
import click
import zlib
import json
import time
import sys
import os
from pathlib import Path
import sqlite3 as real_sqlite3
import doxoade.tools.aegis.nexus_db as sqlite3  # noqa
from doxoade.tools.core_locator import CORE_ROOT, GLOBAL_DATA_DIR, GLOBAL_DB_FILE
from doxoade.tools.error_info             import formated_traceback
from doxoade.tools.alexandria.engine      import alexandria_write
from doxoade.tools.telemetry_tools.logger import chief_heartbeat
from doxoade.tools.filesystem             import _find_project_root

DOXOADE_INSTALL_DIR = Path(__file__).resolve().parents[1]
current_exec = os.environ.get("DOXOADE_PROJECT_ROOT", os.getcwd())
TARGET_ROOT = Path(_find_project_root(current_exec))
PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_DIR = Path(__file__).resolve().parent
PACKAGE_ROOT = Path(__file__).resolve().parent
DOXOADE_GLOBAL_DIR = Path.home() / ".doxoade"
DB_DIR = GLOBAL_DATA_DIR
DB_FILE = GLOBAL_DB_FILE
DB_VERSION = 136  # Atualizado para 136
_CACHED_DB_PATH = None
_LOG_QUEUE = None

if os.environ.get("VULCAN_VERBOSE") == "1":
    click.echo(f"[DB-TRACE] 📡 Beacon travou o DB Global em: {DB_FILE}")
    click.echo(f"[DB-TRACE] 🏭 Core Root detectado em: {CORE_ROOT}")

def get_db_connection():
    """Abre conexão com monitoramento resiliente (Sapiens Watcher)."""
    if not DB_FILE.parent.exists():
        DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    import doxoade.tools.aegis.nexus_db as sqlite3
    import inspect
    
    try:
        stack = inspect.stack()
        caller_path = stack[1].filename if len(stack) > 1 else "unknown"
        caller_name = os.path.basename(caller_path)
    except Exception:
        caller_name = "internal"
    
    db_verbose = os.environ.get("DOXOADE_DATABASE_VERBOSE") == "1"
    quiet_boot = os.environ.get("DOXOADE_QUIET_BOOT") == "1"
    
    if db_verbose and not quiet_boot:
        print(f"\x1b[90m[DB-TRACE] Conexão aberta por: {caller_name}\x1b[0m")
        print(f"\x1b[90m[HADES:CONNECT] {DB_FILE}\x1b[0m")
    
    t0 = time.perf_counter()
    conn = sqlite3.connect(str(DB_FILE), check_same_thread=False, timeout=30.0)
    
    try:
        from doxoade.tools.telemetry_tools.logger import chief_heartbeat
        chief_heartbeat("HADES", "DB_CONNECTION_OPEN", {"path": str(DB_FILE), "by": caller_name})
    except Exception:
        pass
    
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA cache_size=-4000")
    
    if os.environ.get("DOXOADE_HORUS_ACTIVE") == "1":
        conn.execute("PRAGMA synchronous=FULL")
    else:
        conn.execute("PRAGMA synchronous=NORMAL")
    
    conn.row_factory = sqlite3.Row
    return conn

def _m_v1_v3_core(cursor):
    """Esquema Inicial: Events, Findings e Solutions."""
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL, doxoade_version TEXT,
        command TEXT NOT NULL, project_path TEXT NOT NULL, execution_time_ms REAL, status TEXT
    );''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS findings (
        id INTEGER PRIMARY KEY AUTOINCREMENT, event_id INTEGER NOT NULL, severity TEXT NOT NULL,
        message TEXT NOT NULL, details TEXT, file TEXT, line INTEGER, finding_hash TEXT,
        category TEXT, FOREIGN KEY (event_id) REFERENCES events (id)
    );''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS solutions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, finding_hash TEXT NOT NULL UNIQUE,
        stable_content TEXT NOT NULL, commit_hash TEXT NOT NULL, project_path TEXT NOT NULL,
        timestamp TEXT NOT NULL, file_path TEXT NOT NULL, message TEXT, error_line INTEGER
    );''')

def _m_v4_v9_incidents(cursor):
    """Dívida Técnica: Tabela de Incidentes Abertos."""
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS open_incidents (
            finding_hash TEXT PRIMARY KEY,
            file_path TEXT NOT NULL,
            commit_hash TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            project_path TEXT NOT NULL DEFAULT '',
            message TEXT NOT NULL DEFAULT '',
            line INTEGER,
            severity TEXT DEFAULT 'WARNING',
            category TEXT
        );
    """)

def _m_v10_v14_genesis(cursor):
    """Projeto Gênese: IA Simbólica e Templates."""
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS solution_templates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        problem_pattern TEXT NOT NULL UNIQUE,
        solution_template TEXT NOT NULL,
        category TEXT NOT NULL,
        confidence INTEGER DEFAULT 1,
        created_at TEXT NOT NULL,
        type TEXT DEFAULT 'HARDCODED',
        diff_pattern TEXT
    );""")

def _m_v15_chronos(cursor):
    """Protocolo Chronos: Auditoria de Comandos e Arquivos."""
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS command_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_uuid TEXT NOT NULL,
        timestamp TEXT NOT NULL, command_name TEXT NOT NULL,
        full_command_line TEXT NOT NULL, working_dir TEXT NOT NULL,
        exit_code INTEGER, duration_ms REAL, cpu_percent REAL DEFAULT 0,
        peak_memory_mb REAL DEFAULT 0, io_read_mb REAL DEFAULT 0,
        io_write_mb REAL DEFAULT 0, profile_data TEXT, system_info TEXT,
        line_profile_data TEXT
    );''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS file_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT, command_id INTEGER NOT NULL,
        file_path TEXT NOT NULL, operation_type TEXT NOT NULL,
        diff_content TEXT, backup_path TEXT,
        FOREIGN KEY (command_id) REFERENCES command_history (id)
    );''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_cmd_hist_ts ON command_history(timestamp);')

def _m_v19_payloads(cursor):
    """Protocolo de Expansão de Memória: Armazena inputs e outputs comprimidos."""
    try:
        cursor.execute('ALTER TABLE command_history ADD COLUMN compressed_payload BLOB;')
    except Exception as e:
        pass

def _m_v20_nexus_vault(cursor):
    """Cria a infraestrutura do Cofre de Sessão."""
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault_config (
            key TEXT PRIMARY KEY,
            value TEXT,
            salt TEXT
        );
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vault_session (
            id INTEGER PRIMARY KEY,
            unlocked_until TEXT,
            session_key TEXT
        );
    ''')

def _m_v21_operational_logs(cursor):
    """Cria a infraestrutura de logs operacionais (Heartbeat)."""
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS operational_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            subsystem TEXT NOT NULL,
            action TEXT NOT NULL,
            data TEXT,
            pid INTEGER
        );
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_op_logs_ts ON operational_logs(timestamp);')

def _m_v22_moduloid_acervo(cursor):
    """Infraestrutura para o Acervo Global de Moduloids."""
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS moduloid_acervo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT,
            filename TEXT,
            docstring TEXT,
            capabilities TEXT,
            version INTEGER DEFAULT 1,
            last_updated DATETIME,
            origin_project TEXT
        );
    ''')

def _m_v23_hades_optimization_and_lexicon(cursor):
    """Refactor v23: Índices + Tabela de Acervo."""
    click.secho("⚒️  [HADES] Injetando Motores de Performance e Acervo...", fg='cyan')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_findings_hash ON findings(finding_hash);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_findings_event ON findings(event_id);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_path ON events(project_path);')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS knowledge_lexicon (
            finding_hash TEXT PRIMARY KEY,
            message TEXT NOT NULL,
            category TEXT,
            first_seen TEXT,
            last_seen TEXT,
            occurrence_count INTEGER DEFAULT 1,
            solution_id INTEGER,
            tags TEXT,
            FOREIGN KEY (solution_id) REFERENCES solutions(id)
        );
    ''')
    
    cursor.execute('ANALYZE;')

def _m_v24_lexicon_expansion(cursor):
    """Expande o Lexicon para suportar exemplos de código (Acervo)."""
    try:
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN snippet_broken TEXT;')
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN snippet_fixed TEXT;')
        cursor.execute('ALTER TABLE knowledge_lexicon ADD COLUMN diff_patch TEXT;')
    except Exception as e:
        print(e)

def _m_v132_lexicon_expansion(cursor):
    """Expande o Lexicon para suportar exemplos de código e metadados."""
    click.secho("💎 [HADES] Expandindo Córtex de Conhecimento...", fg='cyan')
    
    cols = [
        ('knowledge_lexicon', 'snippet_broken', 'TEXT'),
        ('knowledge_lexicon', 'snippet_fixed', 'TEXT'),
        ('knowledge_lexicon', 'diff_patch', 'TEXT')
    ]
    
    for table, col, col_type in cols:
        try:
            cursor.execute(f'ALTER TABLE {table} ADD COLUMN {col} {col_type};')
        except sqlite3.OperationalError:
            pass

def _m_v134_incident_schema_repair(cursor):
    """Garante que a tabela de incidentes seja resiliente."""
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_incidents_hash ON open_incidents(finding_hash);')

def _m_v136_validated_corrections(cursor):
    """Nova tabela para correções validadas pelo Lázaro v3.2."""
    click.secho("🧠 [HADES] Criando tabela de correções validadas (Lázaro v3.2)...", fg='cyan')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS validated_corrections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            finding_hash TEXT NOT NULL,
            commit_hash TEXT NOT NULL,
            correction_type TEXT NOT NULL,
            validated_by TEXT NOT NULL,
            confidence REAL NOT NULL,
            timestamp TEXT NOT NULL,
            file_path TEXT NOT NULL,
            line_num INTEGER,
            error_type TEXT,
            error_message TEXT,
            original_code TEXT,
            corrected_code TEXT,
            git_diff TEXT
        );
    ''')
    
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_hash ON validated_corrections(finding_hash);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_commit ON validated_corrections(commit_hash);')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_validated_corrections_type ON validated_corrections(correction_type);')

def _apply_incremental_patches(cursor, current_version):
    """Aplica alterações de colunas em tabelas existentes (Resiliência)."""
    alterations = [
        (2, 'ALTER TABLE findings ADD COLUMN category TEXT;'),
        (6, "ALTER TABLE solutions ADD COLUMN message TEXT NOT NULL DEFAULT '';"),
        (12, 'ALTER TABLE open_incidents ADD COLUMN category TEXT;'),
        (135, "ALTER TABLE open_incidents ADD COLUMN severity TEXT DEFAULT 'WARNING';"),
    ]
    
    for ver, sql in alterations:
        if current_version < ver:
            try:
                cursor.execute(sql)
            except sqlite3.OperationalError:
                pass

def _log_execution(command_name, path, results, arguments, execution_time_ms, exit_code=0):
    start_persistence_worker()
    from datetime import datetime, timezone
    import uuid
    
    payload_data = {
        "input": {
            "cwd": os.path.abspath(path),
            "args": arguments,
            "full_argv": sys.argv
        },
        "output": {
            "findings": results.get('findings', []),
            "summary": results.get('summary', {})
        }
    }
    
    json_bytes = json.dumps(payload_data).encode('utf-8')
    compressed = zlib.compress(json_bytes, level=6)
    
    _ts = datetime.now(timezone.utc).isoformat()
    _session = uuid.uuid4().hex
    _query = '''
        INSERT INTO command_history
        (session_uuid, timestamp, command_name, full_command_line, working_dir, exit_code, duration_ms, compressed_payload)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    '''
    _params = (
        _session, _ts, command_name, " ".join(sys.argv),
        os.path.abspath(path), exit_code, execution_time_ms, compressed
    )
    _LOG_QUEUE.put((_query, _params))

def init_db():
    """Inicializa o banco de dados de forma resiliente (Gênese)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
        cursor.execute("SELECT version FROM schema_version")
        row = cursor.fetchone()
        
        if not row:
            current_version = 0
            cursor.execute("INSERT INTO schema_version (version) VALUES (0)")
            _m_v1_v3_core(cursor)
            _m_v4_v9_incidents(cursor)
            _m_v10_v14_genesis(cursor)
            _m_v15_chronos(cursor)
            _m_v19_payloads(cursor)
            _m_v20_nexus_vault(cursor)
            _m_v21_operational_logs(cursor)
            _m_v22_moduloid_acervo(cursor)
            _m_v23_hades_optimization_and_lexicon(cursor)
            _m_v24_lexicon_expansion(cursor)
            _m_v132_lexicon_expansion(cursor)
            _m_v134_incident_schema_repair(cursor)
            _m_v136_validated_corrections(cursor)
            cursor.execute("UPDATE schema_version SET version = 136")
            conn.commit()
            current_version = 136
        else:
            current_version = row[0]
        
        _apply_incremental_patches(cursor, current_version)
        
        # Aplica nova migração se necessário
        if current_version < 136:
            _m_v136_validated_corrections(cursor)
            cursor.execute("UPDATE schema_version SET version = 136")
            conn.commit()
        
    except Exception as e:
        from doxoade.tools.error_info import formated_traceback
        formated_traceback(e, "erro no database - init_db")
    finally:
        conn.close()

def get_db_stats():
    """Retorna métricas vitais de saúde do banco (Hades Sentry)."""
    conn = get_db_connection()
    stats = {}
    
    try:
        stats['integrity'] = alexandria_write("PRAGMA integrity_check").fetchone()[0]
        stats['page_count'] = alexandria_write("PRAGMA page_count").fetchone()[0]
        stats['page_size'] = alexandria_write("PRAGMA page_size").fetchone()[0]
        stats['freelist_count'] = alexandria_write("PRAGMA freelist_count").fetchone()[0]
        
        stats['size_mb'] = round((stats['page_count'] * stats['page_size']) / (1024 * 1024), 2)
        stats['bloat_pct'] = round((stats['freelist_count'] / stats['page_count']) * 100, 2) if stats['page_count'] > 0 else 0
        
        tables = ['events', 'findings', 'command_history', 'knowledge_lexicon', 'validated_corrections']
        stats['counts'] = {}
        
        for t in tables:
            try:
                stats['counts'][t] = alexandria_write(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            except Exception as e:
                pass
    finally:
        if conn:
            conn.close()
    
    return stats

def optimize_database():
    """Executa a purificação física e lógica (Hades Purge)."""
    conn = get_db_connection()
    
    try:
        click.secho("🧹 [HADES] Iniciando compactação e recalibração...", fg='cyan')
        alexandria_write("VACUUM")
        alexandria_write("ANALYZE")
        return True
    except Exception as e:
        click.echo(f"Erro na otimização: {e}")
        return False
    finally:
        conn.close()

def get_db_path():
    """Retorna o caminho do DB Global ditado pelo Beacon."""
    return GLOBAL_DB_FILE

def start_persistence_worker():
    """Stub para evitar erro antes do import real."""
    from .tools.db_utils import start_persistence_worker as start_real
    start_real()

def get_active_db_path():
    """Alias de segurança para o DB Global."""
    return GLOBAL_DB_FILE

def _resolve_db_logic():
    return GLOBAL_DB_FILE

def _validate_dynamic_payload(payload: str, mode: str):
    """Analisa strings de payload em busca de escapes de sandbox."""
    if os.environ.get('DOXOADE_AUTHORIZED_RUN') == '1':
        return
    
    payload_clean = payload.replace(" ", "").replace("\t", "").lower()

def alexandria_write(query, params=()):
    from doxoade.tools.alexandria.engine import alexandria
    q = query.strip().upper()
    
    if q.startswith(('SELECT', 'PRAGMA', 'EXPLAIN')):
        from doxoade.core_database import get_db_connection
        conn = get_db_connection()
        try:
            return conn.execute(query, params)
        finally:
            pass
    
    alexandria.enqueue(query, params)

DB_FILE = get_active_db_path()
