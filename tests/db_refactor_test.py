# tests/db_refactor_test.py
import ast
import unittest
from doxoade.tools.vulcan.db_refactorer import DBMigrator

# Simulação de casos reais encontrados no seu rastreio
CODE_SAMPLES = [
    ("conn.execute('INSERT INTO logs VALUES (?)', (data,))", 
     "alexandria.enqueue('INSERT INTO logs VALUES (?)', (data,))"),
    ("cursor.execute(query, params)", 
     "alexandria.enqueue(query, params)"),
    ("conn.execute('''SELECT * FROM table''')", 
     "alexandria.enqueue('''SELECT * FROM table''', ())")
]

class TestDBRefactor(unittest.TestCase):
    def test_transformation(self):
        migrator = DBMigrator()
        for original, expected in CODE_SAMPLES:
            transformed = migrator.transform_source(original)
            self.assertEqual(transformed.strip(), expected.strip())

if __name__ == '__main__':
    unittest.main()