# Adicione ao doxoade/tests/syntax_fixtures.py

# CASO 5: O "Inception" (Aninhamento triplo)
case_inception = 'f"Nível 1 {f'Nível 2 {f"Nível 3"}"}"'

# CASO 6: O "Ninja ANSI" (Muitos escapes e aspas)
case_ansi = 'print(f"\\033[31m Erro: {type(e).__name__} | Msg: {str(e).replace("\\"", "\'")}\\033[0m")'

# CASO 7: O "Dictionary Hell"
case_dicts = "f'Usuário: {db.get(\'users\')[0][\'name\']} | Status: {status_map[\'active\']}'"
