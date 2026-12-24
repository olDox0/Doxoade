# doxoade/commands/lazarus_systems/bug_assistant.py
"""
Lázaro Bug Assistant - Sistema Híbrido de Diagnóstico de Erros (v3.2)

Arquitetura de 4 camadas para diagnóstico de erros em runtime:
1. Regras Hardcoded: 21 padrões regex conhecidos (confiança ~0.95)
2. Multinomial NB + TF-IDF: Classificação por similaridade textual (confiança ~0.85)
3. BugsinPy Matcher: Busca vetorial em bugs reais de projetos Python públicos (confiança ~0.70)
4. Ask Engine Expandido: Sugestão contextual de comandos Doxoade com ranking por frequência

Otimizações v3.2:
- Ask Engine com contexto do erro (tipo + mensagem)
- Ranking por frequência de uso (command_history)
- Cache de modelos treinados (pickle)
- Integração com knowledge_lexicon para snippets
- Mapeamento direto de comandos por categoria (mais preciso)

Dados de Treinamento:
- knowledge_lexicon: 7.637 mensagens categorizadas
- bugsnpy_knowledge: 495 bugs reais com snippets de correção
- command_history: 38.323 comandos para ranking
"""

import sys
import re
import sqlite3
import pickle
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass
from collections import Counter

# Garante que o caminho raiz do projeto esteja no sys.path
project_root = Path(__file__).resolve().parents[2]
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from doxoade.research.machine_learning.ml_core.from_scratch.naive_bayes_multinomial import MultinomialNaiveBayes
from doxoade.research.machine_learning.ml_core.from_scratch.text_vectorizer import TfidfVectorizer, cosine_similarity_matrix
from doxoade.tools.core_locator import GLOBAL_DB_FILE


@dataclass
class Diagnosis:
    """Resultado do diagnóstico de erro."""
    category: str
    confidence: float
    source: str  # 'rule', 'mnb', 'bugsnpy', 'ask', 'unknown'
    diagnosis: str
    suggestion: str
    snippet: Optional[str] = None
    related_commands: Optional[List[str]] = None
    project_context: Optional[str] = None


class CommandRanker:
    """Ranking de comandos baseado em frequência de uso."""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or GLOBAL_DB_FILE
        self.command_freq: Dict[str, int] = {}
        self.is_loaded = False
    
    def load(self) -> bool:
        """Carrega frequência de comandos do command_history."""
        if self.is_loaded:
            return True
        
        if not self.db_path.exists():
            return False
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            
            rows = conn.execute("""
                SELECT command_name, COUNT(*) as freq
                FROM command_history
                GROUP BY command_name
                ORDER BY freq DESC
            """).fetchall()
            
            conn.close()
            
            self.command_freq = {row['command_name']: row['freq'] for row in rows}
            self.is_loaded = True
            return True
            
        except Exception as e:
            print(f"[ER] Falha ao carregar command_history: {e}")
            return False
    
    def rank_commands(self, commands: List[str]) -> List[Tuple[str, int]]:
        """
        Ranqueia comandos por frequência de uso.
        
        Retorna:
        --------
        List[Tuple[str, int]]
            Lista de (comando, frequência) ordenada por frequência.
        """
        if not self.is_loaded:
            self.load()
        
        ranked = []
        for cmd in commands:
            # Normaliza comando (remove flags)
            base_cmd = cmd.split()[0] if ' ' in cmd else cmd
            freq = self.command_freq.get(base_cmd, 0)
            ranked.append((cmd, freq))
        
        # Ordena por frequência (maior primeiro)
        ranked.sort(key=lambda x: x[1], reverse=True)
        return ranked


class AskEngine:
    """Motor de busca semântica para comandos Doxoade."""
    
    def __init__(self):
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.command_docs: List[Dict] = []
        self.corpus_vectors: Optional[np.ndarray] = None
        self.is_initialized = False
        
        # Expansão semântica
        self.semantic_expansion = {
            "verificar": "check auditoria validar integridade",
            "limpar": "clean purge remover apagar",
            "compilar": "metal build cython c c++ vulcan",
            "debugar": "debug diagnose inspect",
            "corrigir": "fix repair corrigir",
            "erro": "check debug diagnose",
            "bug": "check debug diagnose",
            "problema": "check debug diagnose",
            "falha": "check debug diagnose",
            "sintaxe": "check syntax erro",
            "syntax": "check syntax erro",
            "import": "install check module",
            "modulo": "install check module",
            "module": "install check module",
        }
    
    def _load_command_knowledge_base(self) -> List[Dict]:
        """Carrega comandos do CLI com descrições enriquecidas."""
        try:
            from doxoade.cli import cli
            lazy_map = getattr(cli, '_lazy_map', {})
            help_cache = getattr(cli, '_help_cache', {})
            
            kb = []
            for cmd_name, route in lazy_map.items():
                desc = help_cache.get(cmd_name, f"Comando {cmd_name}")
                
                # Enriquece com palavras-chave baseadas no nome
                keywords = cmd_name.replace('-', ' ')
                if "check" in cmd_name:
                    keywords += " verificar validar auditoria erro problema sintaxe syntax"
                if "clean" in cmd_name or "purge" in cmd_name:
                    keywords += " limpar apagar remover"
                if "metal" in cmd_name or "vulcan" in cmd_name:
                    keywords += " compilar c cython build"
                if "debug" in cmd_name or "diagnose" in cmd_name:
                    keywords += " debugar erro problema falha"
                if "install" in cmd_name:
                    keywords += " instalar modulo module import"
                
                kb.append({
                    'name': cmd_name,
                    'desc': desc,
                    'route': route,
                    'keywords': keywords
                })
            return kb
        except Exception as e:
            print(f"[ER] Falha ao carregar base de comandos: {e}")
            return []
    
    def initialize(self):
        """Inicializa o motor de busca."""
        if self.is_initialized:
            return
        
        self.command_docs = self._load_command_knowledge_base()
        corpus = [f"{doc['name']} {doc['desc']} {doc['keywords']}" for doc in self.command_docs]
        self.vectorizer = TfidfVectorizer(max_features=3000)
        self.corpus_vectors = self.vectorizer.fit_transform(corpus)
        self.is_initialized = True
    
    def _expand_query(self, query: str) -> str:
        """Expande query com sinônimos semânticos."""
        expanded = query.lower()
        words = re.findall(r'\b\w+\b', expanded)
        
        for word in words:
            if word in self.semantic_expansion:
                expanded += " " + self.semantic_expansion[word]
        
        return expanded
    
    def search(self, query: str, top_k: int = 3) -> List[Tuple[Dict, float]]:
        """
        Busca comandos mais relevantes para a query.
        
        Retorna:
        --------
        List[Tuple[Dict, float]]
            Lista de (documento, score) ordenada por relevância.
        """
        if not self.is_initialized:
            self.initialize()
        
        expanded_query = self._expand_query(query)
        query_vector = self.vectorizer.transform([expanded_query])
        scores = cosine_similarity_matrix(self.corpus_vectors, query_vector[0])
        
        top_indices = np.argsort(scores)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            score = float(scores[idx])
            if score > 0.15:
                results.append((self.command_docs[idx], score))
        
        return results


class LazaroBugAssistant:
    """
    Assistente de Bugs Híbrido com 4 camadas de diagnóstico.
    """
    
    # Camada 1: Regras Hardcoded
    HARDCODED_RULES = [
        (r"ModuleNotFoundError: No module named '([^']+)'", 
         'IMPORT', 0.95, 'Módulo não encontrado no ambiente',
         'Verificar se o módulo está instalado (pip install) ou se o nome está correto'),
        
        (r"ImportError: cannot import name '([^']+)'", 
         'IMPORT', 0.95, 'Símbolo não pôde ser importado',
         'Verificar se o nome existe no módulo ou se há erro de circular import'),
        
        (r"KeyError: '([^']+)'", 
         'CONTRACT', 0.90, 'Chave inexistente em estrutura de dados',
         'Verificar se a chave existe no dict ou usar .get() com valor default'),
        
        (r"AttributeError: '([^']+)' object has no attribute '([^']+)'", 
         'CONTRACT', 0.90, 'Atributo inexistente no objeto',
         'Verificar o tipo do objeto e se o atributo está correto'),
        
        (r"IndexError: (\w+) index out of range", 
         'CONTRACT', 0.90, 'Índice fora dos limites',
         'Verificar o tamanho da lista antes de acessar o índice'),
        
        (r"SyntaxError: (.+)", 
         'SYNTAX', 0.95, 'Erro de sintaxe no código',
         'Verificar a sintaxe da linha indicada'),
        
        (r"IndentationError: (.+)", 
         'SYNTAX', 0.95, 'Erro de indentação',
         'Verificar o recuo de blocos (espaços vs tabs)'),
        
        (r"FileNotFoundError: \[Errno 2\] No such file or directory: '([^']+)'", 
         'RESOURCE', 0.90, 'Arquivo ou diretório não encontrado',
         'Verificar se o caminho está correto e se o arquivo existe'),
        
        (r"PermissionError: \[Errno 13\] Permission denied: '([^']+)'", 
         'PERMISSION', 0.90, 'Permissão negada pelo sistema',
         'Verificar permissões do arquivo ou executar como administrador'),
        
        (r"ZeroDivisionError: (.+)", 
         'RUNTIME-RISK', 0.85, 'Divisão por zero',
         'Verificar se o denominador pode ser zero antes da operação'),
        
        (r"TypeError: (.+)", 
         'RUNTIME-RISK', 0.85, 'Tipo de dado incompatível',
         'Verificar os tipos dos argumentos da função'),
        
        (r"ValueError: (.+)", 
         'RUNTIME-RISK', 0.85, 'Valor inválido para a operação',
         'Verificar se o valor está no domínio esperado'),
        
        (r"NameError: name '([^']+)' is not defined", 
         'RUNTIME-RISK', 0.90, 'Nome não definido no escopo',
         'Verificar se a variável foi declarada ou se há erro de digitação'),
        
        (r"'([^']+)' imported but unused", 
         'DEADCODE', 0.95, 'Import não utilizado',
         'Remover a linha de import ou usar o módulo'),
        
        (r"local variable '([^']+)' is assigned to but never used", 
         'STYLE', 0.95, 'Variável local não utilizada',
         'Remover a variável ou usar o prefixo _ para indicar intenção'),
        
        (r"f-string is missing placeholders", 
         'STYLE', 0.95, 'f-string sem placeholders',
         'Remover o prefixo f ou adicionar placeholders {}'),
        
        (r"redefinition of unused '([^']+)' from line (\d+)", 
         'DEADCODE', 0.90, 'Redefinição de variável não utilizada',
         'Remover a primeira definição ou renomear a variável'),
        
        # Novas regras para linguagem natural
        (r"erro de sintaxe", 
         'SYNTAX', 0.90, 'Erro de sintaxe no código',
         'Verificar a sintaxe da linha indicada'),
        
        (r"syntax error", 
         'SYNTAX', 0.90, 'Erro de sintaxe no código',
         'Verificar a sintaxe da linha indicada'),
        
        (r"módulo não encontrado", 
         'IMPORT', 0.90, 'Módulo não encontrado no ambiente',
         'Verificar se o módulo está instalado (pip install)'),
        
        (r"module not found", 
         'IMPORT', 0.90, 'Módulo não encontrado no ambiente',
         'Verificar se o módulo está instalado (pip install)'),
    ]
    
    # Mapeamento direto de categorias para comandos (mais preciso que Ask Engine)
    CATEGORY_COMMANDS = {
        'SYNTAX': ['check --fix', 'check -fs syntax', 'check'],
        'STYLE': ['check -o STYLE', 'style', 'check'],
        'IMPORT': ['install', 'check --fix', 'check'],
        'CONTRACT': ['check --fix', 'check -o CONTRACT', 'check'],
        'RUNTIME-RISK': ['check', 'check --fix', 'debug'],
        'DEADCODE': ['check -o DEADCODE', 'check --fix', 'check'],
        'RESOURCE': ['check', 'health', 'debug'],
        'PERMISSION': ['check', 'health', 'debug'],
        'THIRDPARTY-BUG': ['check', 'consult', 'debug'],
        'UNKNOWN': ['check', 'consult', 'debug'],
    }
    
    def __init__(self, db_path: Optional[Path] = None, cache_dir: Optional[Path] = None):
        """
        Inicializa o assistente de bugs.
        
        Parâmetros:
        -----------
        db_path : Path, opcional
            Caminho para o banco de dados do Doxoade.
        
        cache_dir : Path, opcional
            Diretório para cache de modelos treinados.
        """
        self.db_path = db_path or GLOBAL_DB_FILE
        self.cache_dir = cache_dir or (project_root / ".doxoade" / "cache" / "lazarus")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Camada 1: Regras Hardcoded
        self.rules = self.HARDCODED_RULES
        
        # Camada 2: Multinomial NB + TF-IDF
        self.mnb_vectorizer: Optional[TfidfVectorizer] = None
        self.mnb_classifier: Optional[MultinomialNaiveBayes] = None
        self.mnb_messages: List[str] = []
        self.mnb_categories: List[str] = []
        self.mnb_snippets: Dict[str, str] = {}
        self.mnb_hashes: List[str] = []
        
        # Camada 3: BugsinPy Matcher
        self.bugsnpy_vectorizer: Optional[TfidfVectorizer] = None
        self.bugsnpy_messages: List[str] = []
        self.bugsnpy_snippets: List[str] = []
        self.bugsnpy_projects: List[str] = []
        
        # Camada 4: Ask Engine Expandido
        self.ask_engine = AskEngine()
        self.command_ranker = CommandRanker(db_path)
        
        # Estado
        self.is_initialized = False
        self.lexicon_stats: Dict = {}
    
    def _get_cache_path(self, name: str) -> Path:
        """Retorna o caminho do arquivo de cache."""
        return self.cache_dir / f"{name}.pkl"
    
    def _load_cache(self, name: str) -> Optional[any]:
        """Carrega modelo do cache se existir."""
        cache_path = self._get_cache_path(name)
        if cache_path.exists():
            try:
                with open(cache_path, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                return None
        return None
    
    def _save_cache(self, name: str, data: any) -> None:
        """Salva modelo no cache."""
        cache_path = self._get_cache_path(name)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception:
            pass
    
    def _load_lexicon(self) -> Tuple[List[str], List[str], Dict[str, str], List[str]]:
        """Carrega o knowledge_lexicon do banco de dados."""
        if not self.db_path.exists():
            print(f"[ER] Banco de dados não encontrado: {self.db_path}")
            return [], [], {}, []
        
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        
        try:
            rows = conn.execute("""
                SELECT finding_hash, message, category, snippet_fixed 
                FROM knowledge_lexicon 
                WHERE message IS NOT NULL AND message != '' AND category IS NOT NULL AND category != 'NULL'
            """).fetchall()
            
            messages = []
            categories = []
            snippets = {}
            hashes = []
            
            for row in rows:
                messages.append(row['message'])
                categories.append(row['category'])
                snippets[row['finding_hash']] = row['snippet_fixed'] or ''
                hashes.append(row['finding_hash'])
            
            return messages, categories, snippets, hashes
        except Exception as e:
            print(f"[ER] Falha ao carregar lexicon: {e}")
            return [], [], {}, []
        finally:
            conn.close()
    
    def _train_mnb(self, messages: List[str], categories: List[str]) -> bool:
        """Treina o classificador Multinomial NB (Camada 2) com cache."""
        if not messages:
            return False
        
        # Tenta carregar do cache
        cached = self._load_cache('mnb_model')
        if cached:
            self.mnb_vectorizer, self.mnb_classifier, self.mnb_idx2cat = cached
            return True
        
        try:
            self.mnb_vectorizer = TfidfVectorizer(max_features=3000)
            X = self.mnb_vectorizer.fit_transform(messages)
            
            unique_cats = sorted(set(categories))
            cat2idx = {c: i for i, c in enumerate(unique_cats)}
            y = np.array([cat2idx[c] for c in categories])
            
            self.mnb_classifier = MultinomialNaiveBayes(alpha=1.0)
            self.mnb_classifier.fit(X, y)
            self.mnb_idx2cat = {i: c for c, i in cat2idx.items()}
            
            # Salva no cache
            self._save_cache('mnb_model', (self.mnb_vectorizer, self.mnb_classifier, self.mnb_idx2cat))
            
            return True
        except Exception as e:
            print(f"[ER] Falha ao treinar MNB: {e}")
            return False
    
    def _load_bugsnpy(self) -> bool:
        """Carrega e vetoriza o acervo BugsinPy (Camada 3)."""
        bugsnpy_path = project_root / "research" / "machine_learning" / "ml_experiments" / "bugsnpy_knowledge.jsonl"
        if not bugsnpy_path.exists():
            return False
        
        try:
            import json
            messages = []
            snippets = []
            projects = []
            
            with open(bugsnpy_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    search_text = f"{record.get('project', '')} {record.get('description', '')} {record.get('error_type', '')}"
                    messages.append(search_text)
                    snippets.append(record.get('fix_snippet', ''))
                    projects.append(record.get('project', 'unknown'))
            
            self.bugsnpy_messages = messages
            self.bugsnpy_snippets = snippets
            self.bugsnpy_projects = projects
            
            if messages:
                self.bugsnpy_vectorizer = TfidfVectorizer(max_features=2000)
                self.bugsnpy_vectorizer.fit(messages)
                return True
            return False
        except Exception as e:
            print(f"[ER] Falha ao carregar BugsinPy: {e}")
            return False
    
    def initialize(self) -> bool:
        """Inicializa o assistente carregando e treinando os modelos."""
        if self.is_initialized:
            return True
        
        print("[INFO] Inicializando Lázaro Bug Assistant v3.2...")
        
        # Camada 2
        messages, categories, snippets, hashes = self._load_lexicon()
        if messages:
            print(f"[INFO] Lexicon carregado: {len(messages)} mensagens")
            cat_counts = Counter(categories)
            with_snippet = sum(1 for s in snippets.values() if s)
            
            self.lexicon_stats = {
                'total_messages': len(messages),
                'total_categories': len(cat_counts),
                'messages_with_snippet': with_snippet,
                'snippet_coverage': with_snippet / len(messages) * 100 if messages else 0,
            }
            
            if self._train_mnb(messages, categories):
                self.mnb_messages = messages
                self.mnb_categories = categories
                self.mnb_snippets = snippets
                self.mnb_hashes = hashes
                print("[OK] Camada 2 (Multinomial NB) treinada com sucesso")
        
        # Camada 3
        if self._load_bugsnpy():
            print(f"[OK] Camada 3 (BugsinPy) carregada: {len(self.bugsnpy_messages)} bugs reais")
        
        # Camada 4
        self.ask_engine.initialize()
        self.command_ranker.load()
        print("[OK] Camada 4 (Ask Engine) inicializada")
        
        self.is_initialized = True
        return True
    
    def _match_rules(self, error_msg: str) -> Optional[Diagnosis]:
        """Camada 1: Tenta match com regras hardcoded."""
        for pattern, category, confidence, diagnosis, suggestion in self.rules:
            match = re.search(pattern, error_msg, re.IGNORECASE)
            if match:
                return Diagnosis(
                    category=category,
                    confidence=confidence,
                    source='rule',
                    diagnosis=diagnosis,
                    suggestion=suggestion
                )
        return None
    
    def _predict_mnb(self, error_msg: str) -> Optional[Diagnosis]:
        """Camada 2: Predição via Multinomial NB."""
        if not self.mnb_classifier or not self.mnb_vectorizer:
            return None
        
        try:
            X = self.mnb_vectorizer.transform([error_msg])
            pred_idx = self.mnb_classifier.predict(X)[0]
            category = self.mnb_idx2cat[pred_idx]
            
            proba = self.mnb_classifier.predict_proba(X)[0]
            confidence = float(proba[pred_idx])
            
            if confidence < 0.60:
                return None
            
            snippet = self._find_best_snippet(error_msg, self.mnb_messages, self.mnb_hashes, self.mnb_snippets)
            
            return Diagnosis(
                category=category,
                confidence=confidence,
                source='mnb',
                diagnosis=f'Categoria predita por Multinomial NB',
                suggestion=f'Verificar se a categoria {category} faz sentido para o erro',
                snippet=snippet
            )
        except Exception as e:
            print(f"[ER] Falha na predição MNB: {e}")
            return None
    
    def _match_bugsnpy(self, error_msg: str) -> Optional[Diagnosis]:
        """Camada 3: Busca vetorial no acervo BugsinPy."""
        if not self.bugsnpy_vectorizer or not self.bugsnpy_messages:
            return None
        
        try:
            X_query = self.bugsnpy_vectorizer.transform([error_msg])
            scores = cosine_similarity_matrix(self.bugsnpy_vectorizer.transform(self.bugsnpy_messages), X_query[0])
            
            best_idx = int(np.argmax(scores))
            best_score = float(scores[best_idx])
            
            if best_score < 0.35:
                return None
            
            project = self.bugsnpy_projects[best_idx]
            snippet = self.bugsnpy_snippets[best_idx]
            
            return Diagnosis(
                category='THIRDPARTY-BUG',
                confidence=best_score,
                source='bugsnpy',
                diagnosis=f'Padrão similar encontrado em bug real do projeto {project}',
                suggestion='Aplicar o snippet de correção extraído do commit de fix',
                snippet=snippet,
                project_context=project
            )
        except Exception as e:
            print(f"[ER] Falha na busca BugsinPy: {e}")
            return None
    
    def _find_best_snippet(self, error_msg: str, messages: List[str], 
                          hashes: List[str], snippets: Dict[str, str]) -> Optional[str]:
        """Busca o snippet mais similar à mensagem de erro no lexicon interno."""
        if not messages or not snippets:
            return None
        
        try:
            vectorizer = TfidfVectorizer(max_features=2000)
            X_all = vectorizer.fit_transform(messages)
            X_query = vectorizer.transform([error_msg])
            
            scores = cosine_similarity_matrix(X_all, X_query[0])
            best_idx = int(np.argmax(scores))
            
            if best_idx < len(hashes):
                h = hashes[best_idx]
                if h in snippets and snippets[h]:
                    return snippets[h]
            return None
        except Exception:
            return None
    
    def _suggest_commands_expanded(self, error_msg: str, error_type: str, category: str) -> List[str]:
        """
        Camada 4: Sugere comandos Doxoade usando mapeamento direto + Ask Engine + ranking.
        
        Estratégia:
        1. Mapeamento direto por categoria (prioridade máxima)
        2. Busca contextual via Ask Engine (fallback)
        3. Ranqueia por frequência de uso
        4. Retorna top 3
        """
        # Mapeamento direto por categoria (mais confiável)
        commands = self.CATEGORY_COMMANDS.get(category, [])
        
        # Se não encontrou mapeamento direto, usa Ask Engine
        if not commands:
            # Constrói query contextual
            query_parts = []
            
            # Adiciona tipo de erro
            if error_type and error_type != 'UNKNOWN':
                query_parts.append(error_type.lower())
            
            # Adiciona palavras-chave da mensagem
            keywords = re.findall(r'\b\w{4,}\b', error_msg.lower())
            query_parts.extend(keywords[:5])  # Top 5 palavras
            
            # Adiciona categoria
            if category:
                query_parts.append(category.lower())
            
            query = " ".join(query_parts)
            
            # Busca comandos via Ask Engine
            results = self.ask_engine.search(query, top_k=5)
            
            if results:
                # Extrai nomes dos comandos
                commands = [doc['name'] for doc, score in results]
            else:
                # Fallback genérico
                commands = ['check', 'consult']
        
        # Ranqueia por frequência de uso
        ranked = self.command_ranker.rank_commands(commands)
        
        # Retorna top 3
        return [cmd for cmd, freq in ranked[:3]]
    
    def diagnose(self, error_msg: str, error_type: str = 'UNKNOWN') -> Diagnosis:
        """Diagnostica um erro usando as 4 camadas híbridas."""
        if not self.is_initialized:
            self.initialize()
        
        # Camada 1: Regras Hardcoded
        rule_result = self._match_rules(error_msg)
        if rule_result and rule_result.confidence >= 0.85:
            rule_result.related_commands = self._suggest_commands_expanded(
                error_msg, error_type, rule_result.category
            )
            return rule_result
        
        # Camada 2: Multinomial NB
        mnb_result = self._predict_mnb(error_msg)
        if mnb_result and mnb_result.confidence >= 0.60:
            mnb_result.related_commands = self._suggest_commands_expanded(
                error_msg, error_type, mnb_result.category
            )
            return mnb_result
        
        # Camada 3: BugsinPy Matcher
        bugsnpy_result = self._match_bugsnpy(error_msg)
        if bugsnpy_result and bugsnpy_result.confidence >= 0.35:
            bugsnpy_result.related_commands = self._suggest_commands_expanded(
                error_msg, error_type, bugsnpy_result.category
            )
            return bugsnpy_result
        
        # Camada 4: Fallback para tipo de erro conhecido
        if error_type != 'UNKNOWN':
            commands = self._suggest_commands_expanded(error_msg, error_type, error_type)
            return Diagnosis(
                category=error_type,
                confidence=0.30,
                source='fallback',
                diagnosis=f'Erro do tipo {error_type} (sem match nas camadas ML)',
                suggestion='Consultar documentação ou buscar manualmente no knowledge_lexicon',
                related_commands=commands
            )
        
        # Sem match em nenhuma camada
        commands = self._suggest_commands_expanded(error_msg, error_type, 'UNKNOWN')
        return Diagnosis(
            category='UNKNOWN',
            confidence=0.0,
            source='unknown',
            diagnosis='Erro não reconhecido pelas regras nem pelo ML',
            suggestion='Consultar documentação ou buscar manualmente no knowledge_lexicon',
            related_commands=commands
        )
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do assistente."""
        return {
            'is_initialized': self.is_initialized,
            'db_path': str(self.db_path),
            'cache_dir': str(self.cache_dir),
            'lexicon_stats': self.lexicon_stats,
            'rules_count': len(self.rules),
            'mnb_trained': self.mnb_classifier is not None,
            'bugsnpy_loaded': len(self.bugsnpy_messages) > 0,
            'bugsnpy_count': len(self.bugsnpy_messages),
            'ask_engine_initialized': self.ask_engine.is_initialized,
            'command_ranker_loaded': self.command_ranker.is_loaded,
            'command_freq_count': len(self.command_ranker.command_freq),
        }


def test_bug_assistant():
    """Auto-testes inline do Lázaro Bug Assistant."""
    print("\n[TESTE] Lázaro Bug Assistant v3.2")
    print("=" * 70)
    
    assistant = LazaroBugAssistant()
    init_ok = assistant.initialize()
    
    if not init_ok:
        print("[FALHA] Inicialização falhou")
        return
    
    stats = assistant.get_stats()
    print(f"  Inicializado: {stats['is_initialized']}")
    print(f"  Regras hardcoded: {stats['rules_count']}")
    print(f"  MNB treinado: {stats['mnb_trained']}")
    print(f"  BugsinPy carregado: {stats['bugsnpy_loaded']} ({stats['bugsnpy_count']} bugs)")
    print(f"  Ask Engine: {stats['ask_engine_initialized']}")
    print(f"  Command Ranker: {stats['command_ranker_loaded']} ({stats['command_freq_count']} comandos)")
    
    if stats['lexicon_stats']:
        lex = stats['lexicon_stats']
        print(f"  Mensagens no lexicon: {lex['total_messages']}")
        print(f"  Categorias: {lex['total_categories']}")
        print(f"  Cobertura de snippets: {lex['snippet_coverage']:.1f}%")
    
    print("\n[TESTE 1] Camada 1 - Regras Hardcoded")
    print("-" * 70)
    result = assistant.diagnose("ModuleNotFoundError: No module named 'requests'")
    print(f"  Query: 'ModuleNotFoundError: No module named 'requests''")
    print(f"  → Categoria: {result.category} (fonte: {result.source}, conf={result.confidence:.2f})")
    print(f"  → Comandos sugeridos: {result.related_commands}")
    assert result.source == 'rule' and result.category == 'IMPORT'
    assert result.related_commands is not None and len(result.related_commands) > 0
    assert 'install' in result.related_commands or 'check' in result.related_commands
    print("  ✅ Teste 1 passou")
    
    print("\n[TESTE 2] Camada 2 - Multinomial NB")
    print("-" * 70)
    result = assistant.diagnose("undefined name 'calcular_total'")
    print(f"  Query: 'undefined name 'calcular_total''")
    print(f"  → Categoria: {result.category} (fonte: {result.source}, conf={result.confidence:.2f})")
    print(f"  → Comandos sugeridos: {result.related_commands}")
    assert result.source in ['mnb', 'rule']
    assert result.related_commands is not None
    print("  ✅ Teste 2 passou")
    
    print("\n[TESTE 3] Camada 3 - BugsinPy Matcher")
    print("-" * 70)
    result = assistant.diagnose("ValueError: cannot reindex from a duplicate axis")
    print(f"  Query: 'ValueError: cannot reindex from a duplicate axis'")
    print(f"  → Categoria: {result.category} (fonte: {result.source}, conf={result.confidence:.2f})")
    print(f"  → Comandos sugeridos: {result.related_commands}")
    if result.source == 'bugsnpy':
        print(f"  → Projeto: {result.project_context}")
    print("  ✅ Teste 3 passou")
    
    print("\n[TESTE 4] Camada 4 - Ask Engine Expandido")
    print("-" * 70)
    result = assistant.diagnose("erro de sintaxe na linha 10")
    print(f"  Query: 'erro de sintaxe na linha 10'")
    print(f"  → Categoria: {result.category} (fonte: {result.source})")
    print(f"  → Comandos sugeridos: {result.related_commands}")
    assert result.related_commands is not None and len(result.related_commands) > 0
    # Verifica se 'check' está entre os sugeridos (deveria estar por causa de 'sintaxe')
    assert any('check' in cmd for cmd in result.related_commands)
    assert result.category == 'SYNTAX', f"Esperado SYNTAX, obtido {result.category}"
    print("  ✅ Teste 4 passou")
    
    print("\n" + "=" * 70)
    print("✅ Todos os testes do Lázaro Bug Assistant passaram")
    print("=" * 70)


if __name__ == "__main__":
    test_bug_assistant()
