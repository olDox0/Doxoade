# doxoade/research/machine_leaning/ml_clones/example_runner.py
"""
Executor de Exemplos dos Repositórios Clonados.
Objetivo: Testar exemplos reais de cada repositório para validar funcionamento.
Separação de Concerns: Execução isolada em subprocess. Sem modificação de código.
"""
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple
import time

class ExampleRunner:
    """Executa exemplos de um repositório clonado."""
    
    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.repo_name = repo_path.name
        self.results = []
    
    def find_example_files(self) -> List[Path]:
        """
        Busca arquivos de exemplo comuns.
        Fluxo:
        1. Busca padrões: example*.py, demo*.py, test_*.py, main.py
        2. Retorna lista de caminhos
        """
        patterns = ['example*.py', 'demo*.py', 'main.py', 'train.py', 'test_*.py']
        examples = []
        
        for pattern in patterns:
            examples.extend(self.repo_path.rglob(pattern))
        
        # Filtrar diretórios indesejados
        examples = [
            ex for ex in examples 
            if not any(part in str(ex) for part in ['__pycache__', '.git', 'venv', 'node_modules'])
        ]
        
        return sorted(examples)
    
    def run_example(self, example_path: Path, timeout: int = 60) -> Tuple[bool, str, float]:
        """
        Executa um arquivo de exemplo.
        Fluxo:
        1. Executa em subprocess isolado
        2. Captura stdout/stderr
        3. Retorna (sucesso, output, tempo)
        """
        start_time = time.time()
        
        try:
            result = subprocess.run(
                [sys.executable, str(example_path)],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding='utf-8',
                errors='replace'
            )
            
            elapsed = time.time() - start_time
            success = result.returncode == 0
            
            output = f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
            
            return success, output, elapsed
            
        except subprocess.TimeoutExpired:
            elapsed = time.time() - start_time
            return False, f"[TIMEOUT] Excedeu {timeout}s", elapsed
        except Exception as e:
            elapsed = time.time() - start_time
            return False, f"[ERROR] {type(e).__name__}: {e}", elapsed
    
    def test_all_examples(self, max_examples: int = 3) -> List[Dict]:
        """
        Testa até N exemplos do repositório.
        Fluxo:
        1. Busca arquivos de exemplo
        2. Executa cada um
        3. Coleta resultados
        """
        print(f"\n{'='*70}")
        print(f"🧪 Testando exemplos: {self.repo_name}")
        print(f"{'='*70}")
        
        examples = self.find_example_files()
        
        if not examples:
            print(f"[WARN] Nenhum arquivo de exemplo encontrado")
            return []
        
        print(f"📋 Exemplos encontrados: {len(examples)}")
        print(f"🎯 Testando até {max_examples} exemplos\n")
        
        results = []
        
        for i, example_path in enumerate(examples[:max_examples], 1):
            rel_path = example_path.relative_to(self.repo_path)
            print(f"▶ [{i}/{min(max_examples, len(examples))}] {rel_path}")
            
            success, output, elapsed = self.run_example(example_path)
            
            status_icon = "✔" if success else "✖"
            print(f"   {status_icon} {elapsed:.2f}s")
            
            if not success:
                # Mostrar apenas primeiras linhas do erro
                error_lines = output.split('\n')[:5]
                print(f"   Erro: {' | '.join(error_lines)}")
            
            results.append({
                'file': str(rel_path),
                'success': success,
                'elapsed': elapsed,
                'output_preview': output[:500]  # Primeiros 500 chars
            })
        
        # Resumo
        success_count = sum(1 for r in results if r['success'])
        print(f"\n📊 Resumo: {success_count}/{len(results)} exemplos funcionaram")
        
        return results


def test_all_repos(base_dir: Path, max_examples_per_repo: int = 3) -> Dict[str, List[Dict]]:
    """Testa exemplos de todos os repositórios."""
    all_results = {}
    
    for repo_dir in base_dir.iterdir():
        if repo_dir.is_dir() and (repo_dir / ".git").exists():
            runner = ExampleRunner(repo_dir)
            results = runner.test_all_examples(max_examples_per_repo)
            all_results[repo_dir.name] = results
    
    return all_results


# ==========================================
# AUTO-TESTE / VERIFICAÇÃO DIRETA (ProDeNov 3.1.9)
# ==========================================
if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do example_runner...")
    
    # Teste 1: Instanciação
    print("\n[TESTE 1] Instanciação do runner")
    try:
        test_repo = Path(__file__).parent / "micrograd"
        if test_repo.exists():
            runner = ExampleRunner(test_repo)
            examples = runner.find_example_files()
            print(f"[OK] Runner criado. {len(examples)} exemplos encontrados")
        else:
            print(f"[SKIP] micrograd não encontrado (execute installer.py primeiro)")
    except Exception as e:
        print(f"[FALHA] Teste 1: {e}")
    
    # Teste 2: Execução de exemplos
    print("\n[TESTE 2] Execução de exemplos (limitado a 1 por repo)")
    try:
        results = test_all_repos(Path(__file__).parent, max_examples_per_repo=1)
        print(f"[OK] {len(results)} repositórios testados")
    except Exception as e:
        print(f"[FALHA] Teste 2: {e}")
