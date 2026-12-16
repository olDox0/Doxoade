# doxoade/tests/lib_opt/test_lib_optimizer_unit.py
from pathlib import Path
import ast
from doxoade.tools.vulcan.lib_optimizer import LibOptimizer

def test_optimize_single_file(tmp_path):
    file = tmp_path / 'test.py'
    file.write_text('\n"""Doc"""\ndef f():\n    x_value = 1\n    return x_value\n')
    opt = LibOptimizer()
    report = opt.optimize_file(file)
    assert report.skipped is False
    assert report.docstrings_removed == 1
    assert report.locals_minified >= 1
    ast.parse(file.read_text())

def test_fail_graceful_on_syntax_error(tmp_path):
    file = tmp_path / 'bad.py'
    file.write_text('def broken(')
    opt = LibOptimizer()
    report = opt.optimize_file(file)
    assert report.skipped is True
    assert 'parse error' in report.skip_reason.lower()