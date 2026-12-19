# -*- coding: utf-8 -*-
import os
import sys
import tempfile
import shutil
from pathlib import Path

BS = chr(92)  # backslash via chr(92) -> zero problemas de escape

TEST_ROOT = tempfile.mkdtemp(prefix="doxoade_x_test_")
try:
    # SETUP: root/research/machine_learning/ml_clones/clone_a.py
    ml_dir = Path(TEST_ROOT) / "research" / "machine_learning"
    clones_dir = ml_dir / "ml_clones"
    clones_dir.mkdir(parents=True)
    (clones_dir / "clone_a.py").write_text("x = 1\n", encoding="utf-8")
    (ml_dir / "main_ml.py").write_text("y = 2\n", encoding="utf-8")

    import pathspec

    # ---- TESTE 1: pathspec rejeita backslash ----
    print("=" * 70)
    print("TESTE 1: pathspec rejeita padrao com backslash")
    print("=" * 70)
    bad = "doxoade" + BS + "research" + BS + "ml_clones" + BS
    print("  Input: " + repr(bad))
    try:
        pathspec.PathSpec.from_lines('gitwildmatch', [bad])
        print("  [X] pathspec ACEITOU backslash (inesperado)")
    except Exception as e:
        print("  [OK] pathspec REJEITOU backslash")
        print("       Tipo: " + type(e).__name__)
        print("       Msg : " + str(e)[:80])
    print()

    # ---- TESTE 2: simula _run_dossier_scan ATUAL (sem normalizacao) ----
    print("=" * 70)
    print("TESTE 2: codigo atual (extra_patterns = list(cli_excludes))")
    print("=" * 70)
    cli_excludes = ("research" + BS + "ml_clones" + BS,)
    extra_patterns = list(cli_excludes)  # codigo atual: copia crua
    print("  Passado ao pathspec: " + repr(extra_patterns[0]))
    try:
        pathspec.PathSpec.from_lines('gitwildmatch', extra_patterns)
        print("  [X] aceitou (inconclusivo)")
    except Exception as e:
        print("  [OK] BUG CONFIRMADO - crash ao montar ignore_spec")
        print("       " + type(e).__name__ + ": " + str(e)[:70])
    print()

    # ---- TESTE 3: CORRECAO com caminho absoluto ----
    print("=" * 70)
    print("TESTE 3: correcao aplicada (input = caminho absoluto)")
    print("=" * 70)
    root = TEST_ROOT
    cli_excludes = (str(clones_dir),)
    print("  Input: " + repr(cli_excludes[0]))
    extra = []
    for excl in cli_excludes:
        normalized = excl.replace(BS, '/')
        excl_abs = os.path.abspath(excl)
        if os.path.exists(excl_abs):
            normalized = os.path.relpath(excl_abs, root).replace(BS, '/')
        if normalized and not normalized.endswith('/'):
            normalized += '/'
        extra.append(normalized)
    print("  Normalizado: " + repr(extra[0]))
    try:
        spec = pathspec.PathSpec.from_lines('gitwildmatch', extra)
        m_clone = spec.match_file("research/machine_learning/ml_clones/clone_a.py")
        m_main = spec.match_file("research/machine_learning/main_ml.py")
        print("  match clone_a.py = " + str(m_clone) + " (esperado True)")
        print("  match main_ml.py = " + str(m_main) + " (esperado False)")
        print("  [OK] CORRECAO FUNCIONA" if (m_clone and not m_main) else "  [X] resultado inesperado")
    except Exception as e:
        print("  [X] FALHOU: " + type(e).__name__ + ": " + str(e))
    print()

    # ---- TESTE 4: CORRECAO com backslash (caso real do usuario) ----
    print("=" * 70)
    print("TESTE 4: correcao aplicada (input = backslash + relativo)")
    print("=" * 70)
    # simula o input real: pesquisado a partir do root real do projeto
    real_root = os.path.abspath("doxoade")
    rel_input = "research" + BS + "machine_learning" + BS + "ml_clones" + BS
    print("  Input usuario (-x): " + repr(rel_input))
    extra2 = []
    for excl in (rel_input,):
        normalized = excl.replace(BS, '/')
        excl_abs = os.path.abspath(excl)
        if os.path.exists(excl_abs):
            normalized = os.path.relpath(excl_abs, real_root).replace(BS, '/')
        if normalized and not normalized.endswith('/'):
            normalized += '/'
        extra2.append(normalized)
    print("  Normalizado: " + repr(extra2[0]))
    try:
        spec2 = pathspec.PathSpec.from_lines('gitwildmatch', extra2)
        m = spec2.match_file("research/machine_learning/ml_clones/clone_a.py")
        print("  match clone_a.py = " + str(m) + " (esperado True)")
        print("  [OK] BACKSLASH NORMALIZADO" if m else "  [!] match False - padrao nao bate (ver raiz/CWD)")
    except Exception as e:
        print("  [X] FALHOU: " + type(e).__name__ + ": " + str(e))
    print()

    print("=" * 70)
    print("VEREDICTO")
    print("=" * 70)
    print("  Bug esta em _run_dossier_scan (intelligence.py ~linha 158):")
    print("    extra_patterns = list(cli_excludes)  <-- passa padrao cru")
    print("  _run_analyze_coverage JA tem a normalizacao; _run_dossier_scan NAO.")
    print("=" * 70)

finally:
    shutil.rmtree(TEST_ROOT, ignore_errors=True)