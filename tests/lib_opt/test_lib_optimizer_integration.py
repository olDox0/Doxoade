# doxoade/tests/lib_opt/test_lib_optimizer_integration.py
from pathlib import Path
import ast
from doxoade.tools.vulcan.lib_optimizer import LibOptimizer
FIXTURE_ROOT = Path(__file__).parent / 'fixtures' / 'sample_pkg'

def test_optimize_directory_summary(copy_fixture):
    pkg = copy_fixture(FIXTURE_ROOT)
    opt = LibOptimizer()
    result = opt.optimize_directory(pkg)
    summary = result['summary']
    files = result['files']
    assert summary['files_processed'] == 6
    assert summary['files_optimized'] >= 3
    assert summary['files_skipped'] == 1
    assert summary['docstrings_removed'] >= 2
    assert summary['imports_removed'] >= 1
    assert summary['dead_branches'] >= 1

def test_locals_blocked_not_minified(copy_fixture):
    pkg = copy_fixture(FIXTURE_ROOT)
    file = pkg / 'locals_blocked.py'
    opt = LibOptimizer()
    opt.optimize_directory(pkg)
    code = file.read_text()
    assert 'data_value' in code
    ast.parse(code)

def test_unused_import_removed(copy_fixture):
    pkg = copy_fixture(FIXTURE_ROOT)
    file = pkg / 'unused_import.py'
    opt = LibOptimizer()
    opt.optimize_directory(pkg)
    code = file.read_text()
    assert 'import os' not in code
    assert 'import json' in code