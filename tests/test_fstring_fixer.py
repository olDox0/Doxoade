# doxoade/tests/test_fstring_fixer.py
import unittest

def nexus_v20_precision_scanner(line):
    """
    Motor Nexus v20: Precisão Cirúrgica.
    Rastreia abertura original e substituição para fechar f-strings corretamente
    e alternar aspas em qualquer nível de aninhamento.
    """
    result = []
    i = 0
    # Stack armazena: [original_quote, replacement_quote, brace_level_da_string]
    f_stack = [] 
    
    while i < len(line):
        char = line[i]
        
        # 1. Detectar abertura de f-string
        is_f_start = False
        prefix = ""
        orig_q = None
        
        if i + 1 < len(line) and line[i].lower() == 'f' and line[i+1] in ("'", '"'):
            prefix, orig_q, off = "f", line[i+1], 2
            is_f_start = True
        elif i + 2 < len(line) and line[i:i+2].lower() in ('fr', 'rf') and line[i+2] in ("'", '"'):
            prefix, orig_q, off = line[i:i+2], line[i+2], 3
            is_f_start = True

        if is_f_start:
            # Decide a substituição baseada no pai
            if f_stack:
                parent_replacement = f_stack[-1][1]
                target_q = "'" if parent_replacement == '"' else '"'
            else:
                target_q = orig_q
            
            f_stack.append([orig_q, target_q, 0])
            result.append(f"{prefix}{target_q}")
            i += off
            continue

        if f_stack:
            orig_q, repl_q, b_level = f_stack[-1]
            
            if char == '{':
                f_stack[-1][2] += 1
                result.append(char)
            elif char == '}':
                f_stack[-1][2] = max(0, b_level - 1)
                result.append(char)
            elif char == orig_q and b_level == 0:
                # FECHAMENTO: Encontramos a aspa que fecha a f-string
                # Usamos o replacement para fechar
                result.append(repl_q)
                f_stack.pop()
            elif b_level > 0:
                # DENTRO DA EXPRESSÃO { ... }
                # Se o caractere colidir com o delimitador que estamos usando (repl_q)
                if char == repl_q:
                    if i > 0 and line[i-1] == '\\': # Protege escapes
                        result.append(char)
                    else:
                        # Inverte para a aspa segura
                        result.append("'" if repl_q == '"' else '"')
                else:
                    result.append(char)
            else:
                result.append(char)
        else:
            result.append(char)
        i += 1
        
    return "".join(result)

class TestNexusV20(unittest.TestCase):
    def test_inception_triplo(self):
        # f"A {f'B {f"C"}"}" -> O terror do unparse
        line = 'f"A {f'B {f"C"}"}"'
        fixed = nexus_v20_precision_scanner(line)
        # Nível 0: " | Nível 1: ' | Nível 2: "
        expected = 'f"A {f\'B {f'C"}\'}"'
        self.assertEqual(fixed, expected)
        print(f"\n[OK] Inception: {fixed}")

    def test_split_logic(self):
        # Caso do split: Se a externa é ", e interna é ', NÃO deve mexer.
        line = "print(f\"Value: {'\\n'.join(obj.split('\''))}\")"
        fixed = nexus_v20_precision_scanner(line)
        self.assertEqual(fixed, line)
        print(f"[OK] Split: {fixed}")

    def test_vulcan_real(self):
        line = 'f"Agressivos : {', '.join(funcs) or 'nenhum'}"'
        fixed = nexus_v20_precision_scanner(line)
        expected = "f\"Agressivos : {', '.join(funcs) or 'nenhum'}\""
        self.assertEqual(fixed, expected)
        print(f"[OK] Vulcan: {fixed}")

if __name__ == "__main__":
    unittest.main()
