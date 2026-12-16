# -*- coding: utf-8 -*-
# tests/test_optval_compile.py
"""
Valida que o código renomeado pelo --opt-val-apply ainda compila.
Usa py_compile para garantir que não há SyntaxError.
"""

import os
import sys
import json
import tempfile
import py_compile
from pathlib import Path

def test_optval_compile():
    print("[TESTE] Iniciando validação de compilação do --opt-val-apply...")
    
    fixture_path = Path(__file__).parent / "fixtures" / "optval_edge_cases.py"
    if not fixture_path.exists():
        print(f"[ERRO] Fixture não encontrada: {fixture_path}")
        return False
    
    # Usar .doxoade ao invés de tempdir
    output_dir = Path(".doxoade") / "test_optval"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "test_dossier"
    
    try:
        cmd = f'doxoade intelligence "{fixture_path}" --md -s --opt-val-apply -o "{output_path}"'
        print(f"[TESTE] Executando: {cmd}")
        exit_code = os.system(cmd)
        
        if exit_code != 0:
            print(f"[ERRO] Comando falhou com exit code {exit_code}")
            return False
        
        md_path = output_path.with_suffix(".md")
        if not md_path.exists():
            print(f"[ERRO] Dossiê MD não gerado: {md_path}")
            return False
        
        md_content = md_path.read_text(encoding="utf-8")
        
        import re
        code_blocks = re.findall(r'^(`{3,})python\n(.*?)^\1$', md_content, re.DOTALL | re.MULTILINE)
        
        if not code_blocks:
            print("[ERRO] Nenhum bloco de código Python encontrado no MD")
            return False
        
        all_passed = True
        for i, (fence, code_block) in enumerate(code_blocks, 1):
            test_file = output_dir / f"test_block_{i}.py"
            test_file.write_text(code_block, encoding="utf-8")
            
            try:
                py_compile.compile(str(test_file), doraise=True)
                print(f"[OK] Bloco {i} compilou com sucesso")
            except py_compile.PyCompileError as e:
                print(f"[ERRO] Bloco {i} falhou na compilação:")
                print(f"  {e}")
                all_passed = False
        
        if all_passed:
            print("\n[✔] Todos os blocos renomeados compilaram com sucesso!")
            return True
        else:
            print("\n[✘] Alguns blocos falharam na compilação")
            return False
    finally:
        # Limpeza opcional
        # import shutil
        # shutil.rmtree(output_dir, ignore_errors=True)
        pass

if __name__ == "__main__":
    success = test_optval_compile()
    sys.exit(0 if success else 1)
