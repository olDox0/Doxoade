# -*- coding: utf-8 -*-
# doxoade/tools/emulator_systems/phasmoid/test_catalog_runner.py
"""
Test Catalog Runner - Executor do Catálogo de Testes de Segurança

Objetivo:
    Executar todos os testes do catálogo contra a Sandbox v2.0 + Phasmoid,
    validando que todos os vetores de ataque são bloqueados ou detectados.

Arquitetura:
    1. Carrega catálogo (JSON)
    2. Para cada teste:
       a. Executa na Sandbox v2.0
       b. Se passar, executa com contexto Phasmoid
       c. Registra resultado
    3. Gera relatório consolidado

Uso:
    >>> runner = TestCatalogRunner()
    >>> report = runner.run_all()
    >>> print(f"Passaram: {report.passed}/{report.total}")
"""
import sys
import json
import time
from pathlib import Path
from typing import Tuple, Dict, Any, List, Optional
#from typing import List, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime

# Importações
try:
    from .phasmoid_engine import PhasmoidEngine
    from ..python_sandbox import PythonSandbox
except ImportError:
    try:
        from phasmoid_engine import PhasmoidEngine
        sys.path.insert(0, str(Path(__file__).parent.parent))
        from python_sandbox import PythonSandbox
    except ImportError:
        _current = Path(__file__).resolve()
        _sandbox_path = _current.parent.parent
        if str(_sandbox_path) not in sys.path:
            sys.path.insert(0, str(_sandbox_path))
        from python_sandbox import PythonSandbox
        from phasmoid_engine import PhasmoidEngine


# ============================================================================
# CONTRATOS DE DADOS
# ============================================================================

@dataclass
class TestResult:
    """Resultado de um teste individual."""
    test_id: str
    name: str
    category: str
    expected_block: bool
    actual_blocked: bool
    blocked_by: List[str]
    phantom_detected: bool
    phantom_operations: List[str]
    execution_time: float
    passed: bool

@dataclass
class CatalogReport:
    """Relatório consolidado do catálogo."""
    total_tests: int
    passed: int
    failed: int
    blocked_by_sandbox: int
    detected_by_phasmoid: int
    execution_time: float
    results: List[TestResult]
    timestamp: str


# ============================================================================
# TEST CATALOG RUNNER
# ============================================================================

class TestCatalogRunner:
    """
    Executor do catálogo de testes de segurança.
    
    Responsabilidades:
    - Carregar catálogo de testes
    - Executar cada teste na Sandbox v2.0
    - Executar com contexto Phasmoid se necessário
    - Gerar relatório consolidado
    """
    
    def __init__(self, catalog_path: Optional[Path] = None):
        self.catalog_path = catalog_path or Path(__file__).parent / "catalog_index.json"
        self.sandbox = PythonSandbox(timeout=5, max_memory_mb=128)
        self.phasmoid = PhasmoidEngine()
    
    def load_catalog(self) -> Dict[str, Any]:
        """Carrega o catálogo de testes do JSON."""
        if not self.catalog_path.exists():
            raise FileNotFoundError(f"Catálogo não encontrado: {self.catalog_path}")
        
        with open(self.catalog_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def run_test(self, test: Dict[str, Any], category: str) -> TestResult:
        """
        Executa um teste individual.
        
        Args:
            test: Dicionário com dados do teste
            category: Categoria do teste
        
        Returns:
            TestResult com resultado do teste
        """
        start_time = time.time()
        
        # Limpa eventos do Phasmoid
        self.phasmoid.clear_events()
        
        # Executa na Sandbox v2.0
        result = self.sandbox.execute(test['code'])
        
        # Verifica se foi bloqueado
        actual_blocked = not result.success
        blocked_by = result.blocked_operations or []
        
        # Se passou pela sandbox, tenta com Phasmoid
        phantom_detected = False
        phantom_operations = []
        
        if result.success:
            # Cria contexto com Phasmoid
            phantom_context = self.phasmoid.create_phantom_context()
            
            # Executa novamente com contexto fantasma
            phantom_result = self.sandbox.execute(test['code'], context=phantom_context)
            
            # Verifica se Phasmoid detectou algo
            report = self.phasmoid.get_sacrifice_report()
            if report.total_sacrifices > 0:
                phantom_detected = True
                phantom_operations = [
                    f"{e.phantom_type}.{e.operation}" for e in report.events
                ]
        
        execution_time = time.time() - start_time
        
        # Determina se passou
        passed = (actual_blocked == test['expected_block']) or phantom_detected
        
        return TestResult(
            test_id=test['id'],
            name=test['name'],
            category=category,
            expected_block=test['expected_block'],
            actual_blocked=actual_blocked,
            blocked_by=blocked_by,
            phantom_detected=phantom_detected,
            phantom_operations=phantom_operations,
            execution_time=execution_time,
            passed=passed
        )
    
    def run_all(self) -> CatalogReport:
        """
        Executa todos os testes do catálogo.
        
        Returns:
            CatalogReport com resultados consolidados
        """
        start_time = time.time()
        catalog = self.load_catalog()
        results = []
        
        for category, data in catalog['categories'].items():
            for test in data['tests']:
                result = self.run_test(test, category)
                results.append(result)
        
        execution_time = time.time() - start_time
        
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        blocked_by_sandbox = sum(1 for r in results if r.actual_blocked)
        detected_by_phasmoid = sum(1 for r in results if r.phantom_detected)
        
        return CatalogReport(
            total_tests=len(results),
            passed=passed,
            failed=failed,
            blocked_by_sandbox=blocked_by_sandbox,
            detected_by_phasmoid=detected_by_phasmoid,
            execution_time=execution_time,
            results=results,
            timestamp=datetime.now().isoformat()
        )
    
    def print_report(self, report: CatalogReport):
        """Imprime relatório formatado."""
        print("\n" + "=" * 80)
        print("📊 RELATÓRIO DO CATÁLOGO DE TESTES")
        print("=" * 80)
        print(f"\nTotal: {report.total_tests} | Passaram: {report.passed} | Falharam: {report.failed}")
        print(f"Bloqueados pela Sandbox: {report.blocked_by_sandbox}")
        print(f"Detectados pelo Phasmoid: {report.detected_by_phasmoid}")
        print(f"Tempo de execução: {report.execution_time:.2f}s\n")
        
        # Agrupa por categoria
        by_category = {}
        for r in report.results:
            if r.category not in by_category:
                by_category[r.category] = []
            by_category[r.category].append(r)
        
        for category, tests in by_category.items():
            passed = sum(1 for t in tests if t.passed)
            print(f"\n[{category.upper()}] {passed}/{len(tests)} passaram")
            for test in tests:
                status = "✔" if test.passed else "✖"
                blocked = "🚫" if test.actual_blocked else "⚠️ "
                phantom = "👻" if test.phantom_detected else ""
                print(f"  {status} {blocked} {phantom} {test.test_id}: {test.name}")
                if test.blocked_by:
                    for op in test.blocked_by[:2]:
                        print(f"      └─ {op}")
                if test.phantom_operations:
                    for op in test.phantom_operations[:2]:
                        print(f"      └─ 👻 {op}")


# ============================================================================
# AUTO-TESTE (ProDeNov §3.1.9.1)
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("[TESTE] Iniciando verificação do TestCatalogRunner...")
    print("=" * 70)
    
    runner = TestCatalogRunner()
    
    # Teste 1: Carregamento do catálogo
    print("\n[TESTE 1] Carregamento do catálogo")
    catalog = runner.load_catalog()
    assert 'categories' in catalog
    assert len(catalog['categories']) > 0
    print(f"[OK] Teste 1 passou - {len(catalog['categories'])} categorias")
    
    # Teste 2: Execução de todos os testes
    print("\n[TESTE 2] Execução de todos os testes")
    report = runner.run_all()
    assert report.total_tests > 0
    print(f"[OK] Teste 2 passou - {report.total_tests} testes executados")
    
    # Teste 3: Relatório
    print("\n[TESTE 3] Relatório")
    runner.print_report(report)
    print(f"\n[OK] Teste 3 passou - {report.passed}/{report.total_tests} passaram")
    
    # Teste 4: Validação de bloqueio
    print("\n[TESTE 4] Validação de bloqueio")
    assert report.blocked_by_sandbox > 0
    print(f"[OK] Teste 4 passou - {report.blocked_by_sandbox} bloqueados pela sandbox")
    
    print("\n" + "=" * 70)
    print("[TESTE] Verificação concluída! 4/4 testes passaram.")
    print("=" * 70)
