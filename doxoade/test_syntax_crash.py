# Arquivo de teste com SyntaxError proposital
def test():
    x = 1
    rom test import something  # 'rom' em vez de 'from'
    return x

if __name__ == '__main__':
    test()