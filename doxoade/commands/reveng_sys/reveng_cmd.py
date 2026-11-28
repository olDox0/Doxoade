import os
import sys
import subprocess
from pathlib import Path
import click

try:
    from doxoade.commands.reveng_sys.diagnostic import diagnose_target
except ImportError:
    try:
        from .diagnostic import diagnose_target
    except ImportError:
        diagnose_target = None


def _reveng_logic(args: list) -> int:
    if not args or (len(args) == 1 and args[0] in ("--help", "-h", "help")):
        print("Uso: doxoade reveng <comando> [alvo/binario] [opções...]")
        print("\nComandos disponíveis:")
        print("  diagnose [--auto | arquivo.c]  Audita fontes C e correlaciona alertas do compilador")
        print("  doctor                         Executa bateria de diagnósticos internos no binário")
        print("  defaultier                     Descompila funções em pseudo-C (goto ou --structured)")
        print("  disasm                         Desmontador de instruções x86/x86-64")
        print("  cfg                            Gera o grafo de fluxo de controle (CFG)")
        print("  functions                      Detecta funções e reconstrói o call graph")
        print("  xref                           Tabela de referências cruzadas")
        print("  dominators                     Calcula dominadores imediatos e detecta loops")
        return 0 if (args and args[0] in ("--help", "-h", "help")) else 1

    cmd_name = args[0]
    valid_cmds = ["doctor", "defaultier", "disasm", "cfg", "functions", "xref", "dominators", "diagnose", "rfc"]
    if cmd_name not in valid_cmds:
        print(f"[ER] Comando '{cmd_name}' não reconhecido. Use um de: {', '.join(valid_cmds)}")
        return 1

    # --- ROTA AUTÔNOMA: RFC BRIDGE (Sonda B1) ---
    if cmd_name == "rfc":
        from doxoade.commands.reveng_sys.bridge_rfc import run_bridge_rfc
        if len(args) < 2:
            print("[ER] Uso: doxoade reveng rfc <binario> [--func <nome>]")
            return 1
        binario = args[1]
        func = "for_canonical"
        for i, a in enumerate(args):
            if a == "--func" and i + 1 < len(args):
                func = args[i + 1]
        return run_bridge_rfc(binario, func)

    # --- ROTA AUTÔNOMA: DIAGNOSE ---
    if cmd_name == "diagnose":
        if len(args) > 1 and args[1] in ("--help", "-h"):
            print("Uso: doxoade reveng diagnose [--auto | arquivo_alvo.c]")
            print("Audita arquivos C contra redefinições de função, protótipos ausentes")
            print("e integra os resultados do 'doxoade check' para identificar causas-raiz.")
            return 0

        target = args[1] if len(args) > 1 else "--auto"
        if diagnose_target is None:
            print("[ER] Módulo 'diagnostic.py' não encontrado.")
            return 1

        diagnose_target(target_file=target)
        return 0

    # --- DEMAIS SUBCOMANDOS: Dependem do executável C ---
    if len(args) < 2:
        print(f"[ER] Falta o caminho do binário. Uso: doxoade reveng {cmd_name} <binario>")
        return 1

    binario = args[1]
    if not os.path.exists(binario):
        print(f"[ER] Binário não encontrado: {binario}")
        return 1

    doxreveng_exe = Path("doxoade/tools/rev_eng/bin/doxreveng.exe")
    if not doxreveng_exe.exists():
        doxreveng_exe = Path(__file__).parent.parent.parent / "tools" / "rev_eng" / "bin" / "doxreveng.exe"

    if not doxreveng_exe.exists():
        print("[ER] Binário doxreveng.exe não encontrado. Execute 'doxoade metal build --target doxreveng' primeiro.")
        return 1

    full_cmd = [str(doxreveng_exe), cmd_name, binario] + args[2:]
    print(f"[OK] Executando: {' '.join(full_cmd)}")
    print("-" * 60)
    try:
        result = subprocess.run(full_cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"[ER] Falha ao executar doxreveng: {e}")
        return 1


class RevengCommand(click.Command):
    def __call__(self, *args, **kwargs):
        if len(args) == 1 and isinstance(args[0], (list, tuple)) and not kwargs:
            return _reveng_logic(list(args[0]))
        return super().__call__(*args, **kwargs)


@click.command(
    cls=RevengCommand,
    name="reveng",
    context_settings=dict(ignore_unknown_options=True, allow_extra_args=True),
    add_help_option=False,
)
@click.argument("args", nargs=-1, type=click.UNPROCESSED)
def reveng_cmd(args):
    arg_list = list(args) if args else []
    return _reveng_logic(arg_list)


reveng = reveng_cmd
cli = reveng_cmd
cmd = reveng_cmd


if __name__ == "__main__":
    print("[TESTE] Iniciando verificação do reveng_cmd...")
    print("\n[TESTE 1] Sem argumentos (espera [ER])")
    ret = reveng_cmd([])
    assert ret == 1, "[ER] Deveria falhar sem argumentos"
    print("[OK] Teste 1 passou")

    print("\n[TESTE 2] Comando inválido (espera [ER])")
    ret = reveng_cmd(["invalido", "teste.exe"])
    assert ret == 1, "[ER] Deveria falhar com comando inválido"
    print("[OK] Teste 2 passou")

    print("\n[TESTE 3] Binário inexistente (espera [ER])")
    ret = reveng_cmd(["doctor", "nao_existe.exe"])
    assert ret == 1, "[ER] Deveria falhar com binário inexistente"
    print("[OK] Teste 3 passou")

    print("\n[TESTE 4] Diagnose local em structure.c (espera [OK])")
    ret = reveng_cmd(["diagnose", "doxoade/tools/rev_eng/src/structure.c"])
    assert ret == 0, "[ER] Diagnose falhou"
    print("[OK] Teste 4 passou")

    print("\n[OK] Verificação do reveng_cmd concluída com sucesso.")
