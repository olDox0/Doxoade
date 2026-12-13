# doxoade/research/machine_leaning/ml_clones/dependency_analyzer.py
"""
Analisador de Dependências de Repositórios Clonados.
Objetivo: Identificar dependências, complexidade e adaptabilidade de cada repositório.
Separação de Concerns: Análise estática de código. Sem execução ou modificação.
"""
import re
from pathlib import Path
from typing import Dict, List, Tuple
from collections import defaultdict
import json

class DependencyAnalyzer:
    """Analisa dependências e estrutura de um repositório Python."""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.repo_name = repo_path.name
        self.dependencies = defaultdict(set)
        self.imports = defaultdict(set)
        self.file_count = 0
        self.total_lines = 0
        
    def analyze_requirements(self) -> Dict[str, str]:
        """
        Extrai dependências de requirements.txt, setup.py, pyproject.toml.
        Fluxo:
        1. Busca arquivos de configuração de dependências
        2. Parseia e extrai nomes de pacotes
        3. Retorna dicionário {pacote: versão}
        """
        deps = {}
        
        # requirements.txt
        req_file = self.repo_path / "requirements.txt"
        if req_file.exists():
            with open(req_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Extrair nome do pacote (ignorar versão)
                        match = re.match(r'^([a-zA-Z0-9_-]+)', line)
                        if match:
                            deps[match.group(1)] = line
        
        # setup.py (busca install_requires)
        setup_file = self.repo_path / "setup.py"
        if setup_file.exists():
            with open(setup_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                # Busca padrão: install_requires=['pkg1', 'pkg2']
                matches = re.findall(r"install_requires\s*=\s*\[(.*?)\]", content, re.DOTALL)
                for match in matches:
                    packages = re.findall(r"['\"]([^'\"]+)['\"]", match)
                    for pkg in packages:
                        deps[pkg.split('>=')[0].split('==')[0].split('<')[0].split('>')[0]] = pkg
        
        # pyproject.toml
        pyproject_file = self.repo_path / "pyproject.toml"
        if pyproject_file.exists():
            with open(pyproject_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                # Busca dependencies = [...]
                matches = re.findall(r"dependencies\s*=\s*\[(.*?)\]", content, re.DOTALL)
                for match in matches:
                    packages = re.findall(r"['\"]([^'\"]+)['\"]", match)
                    for pkg in packages:
                        deps[pkg.split('>=')[0].split('==')[0].split('<')[0].split('>')[0]] = pkg
        
        return deps
    
    def analyze_imports(self) -> Dict[str, List[str]]:
        """
        Analisa imports em todos os arquivos .py.
        Fluxo:
        1. Itera sobre arquivos Python
        2. Extrai linhas de import
        3. Classifica como stdlib, third-party ou local
        Fluxo:
        """
        imports_by_file = {}
        
        for py_file in self.repo_path.rglob("*.py"):
            # Ignorar diretórios comuns de cache/venv
            if any(part in str(py_file) for part in ['__pycache__', '.git', 'venv', 'node_modules']):
                continue
            
            file_imports = []
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('import ') or line.startswith('from '):
                        file_imports.append(line)
            
            if file_imports:
                imports_by_file[str(py_file.relative_to(self.repo_path))] = file_imports
        
        return imports_by_file
    
    def count_lines_and_files(self) -> Tuple[int, int]:
        """Conta arquivos Python e linhas totais."""
        file_count = 0
        total_lines = 0
        
        for py_file in self.repo_path.rglob("*.py"):
            if any(part in str(py_file) for part in ['__pycache__', '.git', 'venv', 'node_modules']):
                continue
            
            file_count += 1
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                total_lines += sum(1 for _ in f)
        
        return file_count, total_lines
    
    def classify_imports(self, imports: Dict[str, List[str]]) -> Dict[str, set]:
        """
        Classifica imports em: stdlib, third-party, local.
        Fluxo:
        1. Lista completa de stdlib (Python 3.12)
        2. Identifica imports locais (relativos ou do próprio repo)
        3. Resto é third-party
        """
        # Lista COMPLETA de stdlib Python 3.12
        STDLIB_MODULES = {
            # Built-ins e módulos fundamentais
            'builtins', '__builtin__', '__main__', 'sys', 'os', 'io', 'pathlib',
            'abc', 'ast', 'atexit', 'contextlib', 'copy', 'copyreg', 'dataclasses',
            'datetime', 'enum', 'functools', 'gc', 'inspect', 'itertools', 'keyword',
            'linecache', 'locale', 'logging', 'math', 'operator', 'pickle', 'pprint',
            're', 'reprlib', 'signal', 'string', 'struct', 'subprocess', 'threading',
            'time', 'traceback', 'tracemalloc', 'types', 'typing', 'warnings', 'weakref',
            
            # Coleções e estruturas de dados
            'array', 'bisect', 'collections', 'heapq', 'queue', 'sortedcontainers',
            
            # Numéricos e matemáticos
            'decimal', 'fractions', 'numbers', 'random', 'statistics',
            
            # I/O e serialização
            'base64', 'binascii', 'codecs', 'csv', 'hashlib', 'hmac', 'json',
            'shelve', 'sqlite3', 'xml', 'zipfile', 'zlib',
            
            # Rede e internet
            'http', 'urllib', 'socket', 'ssl', 'email', 'ftplib', 'imaplib',
            'poplib', 'smtplib', 'xmlrpc',
            
            # Desenvolvimento
            'argparse', 'click', 'configparser', 'doctest', 'pdb', 'profile',
            'timeit', 'unittest', 'venv',
            
            # Sistema e processos
            'ctypes', 'getpass', 'platform', 'posixpath', 'pwd', 'grp', 'fcntl',
            
            # Multimídia
            'audioop', 'colorsys', 'imghdr', 'sndhdr', 'wave',
            
            # Outros
            'calendar', 'difflib', 'filecmp', 'fileinput', 'fnmatch', 'glob',
            'gzip', 'lzma', 'shutil', 'tempfile', 'textwrap', 'uuid',
        }
        
        classified = {'stdlib': set(), 'third_party': set(), 'local': set()}
        
        for file_path, file_imports in imports.items():
            for imp in file_imports:
                # Extrair nome do módulo
                if imp.startswith('from '):
                    match = re.match(r'from\s+([a-zA-Z0-9_.]+)', imp)
                else:
                    match = re.match(r'import\s+([a-zA-Z0-9_.]+)', imp)
                
                if match:
                    module = match.group(1).split('.')[0]
                    
                    # Classificação
                    if imp.startswith('from .') or imp.startswith('import .'):
                        classified['local'].add(module)
                    elif module in STDLIB_MODULES:
                        classified['stdlib'].add(module)
                    else:
                        classified['third_party'].add(module)
        
        return classified
    
    def full_analysis(self) -> Dict:
        """Executa análise completa do repositório."""
        print(f"\n{'='*70}")
        print(f"🔍 Analisando: {self.repo_name}")
        print(f"{'='*70}")
        
        # Contar arquivos e linhas
        self.file_count, self.total_lines = self.count_lines_and_files()
        print(f"📊 Arquivos Python: {self.file_count}")
        print(f"📊 Linhas totais: {self.total_lines:,}")
        
        # Analisar dependências
        deps = self.analyze_requirements()
        print(f"\n📦 Dependências declaradas: {len(deps)}")
        for pkg, version in sorted(deps.items()):
            print(f"   • {pkg}: {version}")
        
        # Analisar imports
        imports = self.analyze_imports()
        classified = self.classify_imports(imports)
        
        print(f"\n📥 Imports encontrados:")
        print(f"   • Stdlib: {len(classified['stdlib'])} módulos")
        print(f"   • Third-party: {len(classified['third_party'])} módulos")
        print(f"   • Local: {len(classified['local'])} módulos")
        
        if classified['third_party']:
            print(f"\n   Third-party details:")
            for pkg in sorted(classified['third_party']):
                print(f"      - {pkg}")
        
        # Calcular score de adaptabilidade
        adaptability_score = self._calculate_adaptability_score(deps, classified)
        print(f"\n🎯 Score de Adaptabilidade: {adaptability_score}/100")
        print(f"   (Quanto maior, mais fácil de adaptar para uso interno)")
        
        return {
            'repo_name': self.repo_name,
            'file_count': self.file_count,
            'total_lines': self.total_lines,
            'dependencies': deps,
            'imports_classified': classified,
            'adaptability_score': adaptability_score
        }
    
    def _calculate_adaptability_score(self, deps: Dict, classified: Dict) -> int:
        """
        Calcula score de adaptabilidade (0-100).
        Critérios:
        - Menos dependências = melhor
        - Dependências leves (numpy) = melhor
        - Dependências pesadas (torch, tensorflow) = pior
        - Código menor = melhor
        """
        score = 100
        
        # Penalizar por número de dependências
        score -= len(deps) * 2
        
        # Penalizar por dependências pesadas
        heavy_deps = {'torch', 'tensorflow', 'jax', 'transformers', 'datasets'}
        heavy_found = set(deps.keys()) & heavy_deps
        score -= len(heavy_found) * 10
        
        # Penalizar por tamanho do código
        if self.total_lines > 10000:
            score -= 20
        elif self.total_lines > 5000:
            score -= 10
        
        # Bonus por código pequeno e limpo
        if self.total_lines < 500:
            score += 10
        
        return max(0, min(100, score))


def analyze_all_repos(base_dir: Path) -> List[Dict]:
    """Analisa todos os repositórios no diretório base."""
    results = []
    
    for repo_dir in base_dir.iterdir():
        if repo_dir.is_dir() and (repo_dir / ".git").exists():
            analyzer = DependencyAnalyzer(repo_dir)
            result = analyzer.full_analysis()
            
            # CORREÇÃO: Converter sets para lists antes de serializar
            if 'imports_classified' in result:
                for key in result['imports_classified']:
                    result['imports_classified'][key] = sorted(list(result['imports_classified'][key]))
            
            results.append(result)
    
    # Salvar relatório
    report_file = base_dir / "dependency_report.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*70}")
    print(f"✅ Relatório salvo em: {report_file}")
    print(f"{'='*70}\n")
    
    return results


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do dependency_analyzer...")
    
    # Teste 1: Instanciação
    print("\n[TESTE 1] Instanciação do analyzer")
    try:
        test_repo = Path(__file__).parent / "micrograd"
        if test_repo.exists():
            analyzer = DependencyAnalyzer(test_repo)
            print(f"[OK] Analyzer criado para: {analyzer.repo_name}")
        else:
            print(f"[SKIP] micrograd não encontrado (execute installer.py primeiro)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
    
    # Teste 2: Análise completa
    print("\n[TESTE 2] Análise completa de todos os repos")
    try:
        results = analyze_all_repos(Path(__file__).parent)
        print(f"[OK] {len(results)} repositórios analisados")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
