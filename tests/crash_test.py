# crash_test.py
def sub_rotina():
    print("Iniciando falha...")
    x = 10 / 0  # <--- CRIME

def erro_escopo():
    print(val) # <--- val não existe no escopo local ainda
    val = 10

def main():
    sub_rotina()

if __name__ == "__main__":
    #main()
    erro_escopo()