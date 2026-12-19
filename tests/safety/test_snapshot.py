# -*- coding: utf-8 -*-
"""Testes de snapshot com repositório Git real. Rodar: pytest  OU  python tests/safety/test_snapshot.py"""
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from doxoade.tools.git import safety


def _git(repo: Path, *args: str) -> str:
    res = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return res.stdout


def _repo(tmp: Path) -> Path:
    _git(tmp, "init", "-q")
    _git(tmp, "config", "user.email", "t@t")
    _git(tmp, "config", "user.name", "t")
    (tmp / ".gitignore").write_text("*.dat\nvenv/\n", encoding="utf-8")
    (tmp / "a.py").write_text("print(1)\n", encoding="utf-8")
    _git(tmp, "add", ".")
    _git(tmp, "commit", "-q", "-m", "base")
    return tmp


def test_snapshot_preserva_nao_rastreado(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "novo.py").write_text("x = 2\n", encoding="utf-8")
    info = safety.create_snapshot(repo, "teste")
    assert info is not None
    tree = _git(repo, "ls-tree", "-r", "--name-only", info.ref)
    assert "novo.py" in tree


def test_snapshot_protege_ignorado_em_always_protect(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "doxoade" / "research").mkdir(parents=True)
    (repo / "doxoade" / "research" / "dados.dat").write_text("pesquisa", encoding="utf-8")
    info = safety.create_snapshot(repo, "teste")
    tree = _git(repo, "ls-tree", "-r", "--name-only", info.ref)
    assert "doxoade/research/dados.dat" in tree


def test_snapshot_ignora_ignorado_fora_da_lista(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "solto.dat").write_text("lixo", encoding="utf-8")
    info = safety.create_snapshot(repo, "teste")
    tree = _git(repo, "ls-tree", "-r", "--name-only", info.ref)
    assert "solto.dat" not in tree


def test_snapshot_reporta_arquivo_grande(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "grande.bin").write_bytes(b"0" * (6 * 1024 * 1024))
    info = safety.create_snapshot(repo, "teste")
    assert any(p == "grande.bin" for p, _ in info.oversized)
    tree = _git(repo, "ls-tree", "-r", "--name-only", info.ref)
    assert "grande.bin" not in tree


def test_indice_real_nao_muda(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "staged.py").write_text("y = 3\n", encoding="utf-8")
    _git(repo, "add", "staged.py")
    antes = _git(repo, "diff", "--cached", "--name-only")
    safety.create_snapshot(repo, "teste")
    depois = _git(repo, "diff", "--cached", "--name-only")
    assert antes == depois == "staged.py\n"


def test_restore_de_um_arquivo_nao_toca_outros(tmp_path: Path):
    repo = _repo(tmp_path)
    (repo / "a.py").write_text("versao_salva\n", encoding="utf-8")
    (repo / "b.py").write_text("b_salvo\n", encoding="utf-8")
    info = safety.create_snapshot(repo, "teste")
    (repo / "a.py").write_text("destruido\n", encoding="utf-8")
    (repo / "b.py").write_text("b_mudou\n", encoding="utf-8")
    safety.restore(repo, info.id, paths=["a.py"])
    assert (repo / "a.py").read_text(encoding="utf-8") == "versao_salva\n"
    assert (repo / "b.py").read_text(encoding="utf-8") == "b_mudou\n"


def test_prune_mantem_snapshot_recente(tmp_path: Path):
    repo = _repo(tmp_path)
    info = safety.create_snapshot(repo, "teste")
    removidos = safety.prune(repo, days=30)
    assert info.ref in safety.list_refs(repo)
    assert removidos == 0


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