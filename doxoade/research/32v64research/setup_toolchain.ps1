função main():
    estado_env = ler_json("logs/env_state_<último>.json")
    ts = timestamp()
    log = abrir_log("logs/setup_" + ts + ".log")
    estado_tc = dicionário vazio

    registrar(log, "INFO", "iniciando setup_toolchain")

    # --- caso 1: gcc existente já cobre -m32 e -m64 ---
    se estado_env.gcc_m32_ok e estado_env.gcc_m64_ok:
        estado_tc.modo = "reutilizar_gcc_existente"
        estado_tc.gcc32 = estado_env.gcc_path
        estado_tc.gcc64 = estado_env.gcc_path
        registrar(log, "INFO", "gcc existente cobre ambos os modos")

    # --- caso 2: precisa de toolchain 32 bits standalone ---
    senão se não estado_env.gcc_m32_ok:
        estado_tc.modo = "instalar_mingw32_standalone"

        # [IDEIA: URL e SHA256 fixos no script, não descobertos em runtime.
        #  Reprodutibilidade > "sempre pegar a última versão"]
        pacote = { url: "<URL fixa MinGW-w64 i686 standalone>",
                   sha256: "<hash fixo>",
                   destino: "toolchain/mingw32/" }

        baixar(pacote.url, "tmp/")
        se sha256("tmp/") != pacote.sha256:
            registrar(log, "ERROR", "checksum do pacote não confere")
            abortar()   # [PENDENTE: abortar ou tentar URL alternativa?]

        extrair("tmp/", pacote.destino)
        estado_tc.gcc32 = pacote.destino + "bin/i686-w64-mingw32-gcc.exe"
        estado_tc.gcc64 = estado_env.gcc_path   # 64 bits usa o existente, se houver
        # [IDEIA: se não houver gcc 64 bits, baixar o par x86_64 do MESMO release,
        #  para manter consistência de versão entre 32 e 64]

        # --- validação obrigatória: compilar E executar hello.c ---
        ok32 = testar_compilacao(estado_tc.gcc32, "hello.c")
        ok64 = testar_compilacao(estado_tc.gcc64, "hello.c")
        se não (ok32 e ok64):
            registrar(log, "ERROR", "validação falhou: 32=" + ok32 + " 64=" + ok64)
            # [PENDENTE: abortar ou registrar degradação?]

    # --- Python 32 bits ---
    se estado_env.python32_existe:
        estado_tc.python32 = estado_env.python32_path
    senão:
        estado_tc.python32 = null
        registrar(log, "WARN", "Python 32 bits ausente; combinações Python/32 serão puladas")

    escrever_json("logs/toolchain_state_" + ts + ".json", estado_tc)
    fechar_log()
    retornar estado_tc
