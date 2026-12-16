# doxoade/tests/test_syntax_recovery.py
import unittest
from pathlib import Path
from doxoade.commands.refactor_systems.refactor_engine import RefactorEngine

class TestSyntaxRecovery(unittest.TestCase):
    def setUp(self):
        self.engine = RefactorEngine()
        self.test_file = Path("tests/temp_broken_syntax.py")
        
    def tearDown(self):
        if self.test_file.exists():
            self.test_file.unlink()

    def test_fix_quote_collision(self):
        # Caso real do hybrid_forge.py (Alfa 264)
        broken_code = """
def forge():
    aggressive_funcs = {"check"}
    candidates = []
    # Colisão de aspas duplas dentro de f-string com aspas duplas
    msg = f"Agressivos : {', '.join(aggressive_funcs) or 'nenhum'}"
    return msg
"""
        self.test_file.write_text(broken_code)
        
        # Executa o fix
        self.engine.fix_fstring_syntax(self.test_file, dry_run=False)
        
        fixed_code = self.test_file.read_text()
        
        # O esperado é que a aspa interna do "nenhum" tenha virado aspa simples
        self.assertIn("'nenhum'", fixed_code)
        self.assertIn('f"Agressivos', fixed_code)
        print("\n[OK] Teste de recuperação de colisão de aspas passou.")

if __name__ == "__main__":
    unittest.main()
