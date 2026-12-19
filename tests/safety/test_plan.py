# tests/safety/test_plan.py
# -*- coding: utf-8 -*-
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from doxoade.tools.git import safety_plan as sp


def _git(repo, *a):
    return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, check=True).stdout


def _repo(tmp: Path) -> Path:
    _git(tmp, "init", "-q")
    _git(tmp, "config", "user.email", "t@t")
    _git(tmp, "config", "user.name", "t")
    (tmp / "a.py").write_text("x = 1\n", encoding="utf-8")
    _git(tmp, "add", ".")
    _git(tmp, "commit", "-q", "-m", "base")
    return tmp


def test_classifica_operacoes():
    assert sp.classify(["reset", "--hard", "HEAD~1"]) == "reset-hard"
    assert sp.classify(["clean", "-fd"]) == "clean-force"
    assert sp.classify(["checkout", "--", "a.py"]) == "checkout-path"
    assert sp.classify(["status"]) is None


def test_reset_hard_lista_modificados(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "a.py").write_text("mudou\n", encoding="utf-8")
    p = sp.plan(repo, ["reset", "--hard"])
    assert p.operation == "reset-hard"
    assert "a.py" in p.affected


def test_clean_lista_nao_rastreados(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "novo.py").write_text("y\n", encoding="utf-8")
    p = sp.plan(repo, ["clean", "-fd"])
    assert "novo.py" in p.affected


def test_sinaliza_delecao_staged(tmp_path: Path):
    repo = _repo(tmp_path)
    _git(repo, "rm", "-q", "--cached", "a.py")
    p = sp.plan(repo, ["reset", "--hard"])
    assert "a.py" in p.staged_deletes


def test_separa_arquivo_grande(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "grande.bin").write_bytes(b"0" * (6 * 1024 * 1024))
    p = sp.plan(repo, ["clean", "-fd"])
    assert any(r == "grande.bin" for r, _ in p.oversized)
    assert "grande.bin" not in p.affected


def test_plan_nao_altera_disco(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "a.py").write_text("mudou\n", encoding="utf-8")
    antes = _git(repo, "status", "--porcelain")
    sp.plan(repo, ["reset", "--hard"])
    assert _git(repo, "status", "--porcelain") == antes
    assert (repo / "a.py").read_text(encoding="utf-8") == "mudou\n"


if __name__ == "__main__":
    tests = [(n, f) for n, f in list(globals().items()) if n.startswith("test_") and callable(f)]
    falhas = 0
    for nome, func in tests:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                func(Path(tmp))
                print(f"[OK]    {nome}")
            except Exception:
                falhas += 1
                print(f"[FALHA] {nome}")
                traceback.print_exc()
    print(f"\n{len(tests) - falhas}/{len(tests)} testes passaram.")
    sys.exit(1 if falhas else 0)

def test_plan_nao_cria_config(tmp_path: Path):
    repo = _repo(tmp_path)
    sp.plan(repo, ["reset", "--hard"])
    assert not (repo / ".doxoade" / "safety.toml").exists()
