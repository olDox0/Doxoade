# -*- coding: utf-8 -*-
"""Testes de safety_config. Rodar com pytest OU diretamente: python tests/safety/test_config.py"""
import sys
import tempfile
import traceback
from pathlib import Path

if __name__ == "__main__":
    # Permite executar o arquivo direto: garante que a raiz do projeto esteja no path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from doxoade.tools.git import safety_config as sc


def test_cria_config_na_primeira_execucao(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("*.dat\n", encoding="utf-8")
    cfg, mudou = sc.load_or_create(tmp_path)
    assert (tmp_path / ".doxoade" / "safety.toml").exists()
    assert mudou is False
    assert cfg.max_mb == 5.0
    assert "doxoade/research/" in cfg.always_protect


def test_detecta_mudanca_no_gitignore(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("*.dat\n", encoding="utf-8")
    sc.load_or_create(tmp_path)
    (tmp_path / ".gitignore").write_text("*.dat\n*.7z\n", encoding="utf-8")
    _, mudou = sc.load_or_create(tmp_path)
    assert mudou is True


def test_sync_registra_novo_hash(tmp_path: Path):
    (tmp_path / ".gitignore").write_text("*.dat\n", encoding="utf-8")
    sc.load_or_create(tmp_path)
    (tmp_path / ".gitignore").write_text("*.dat\n*.7z\n", encoding="utf-8")
    sc.sync_gitignore_hash(tmp_path)
    _, mudou = sc.load_or_create(tmp_path)
    assert mudou is False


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

