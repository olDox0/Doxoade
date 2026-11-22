/* degrau0.c — alvo de teste para o doxreveng (Degrau 0)
 *
 * Elementos deliberados para exercitar o parser e, depois, o desmontador:
 *   - 4 funções: main, parse_args, process, report
 *   - switch em process (gera tabela de saltos ou cadeia de comparações)
 *   - loops em parse_args e report (geram blocos básicos com back-edge)
 *   - if/else em main e parse_args (geram saltos condicionais)
 *   - chamadas de libc: strlen, strcmp, printf
 *   - chamada via ponteiro de função (força salto indireto, mesmo com -O2)
 *   - alocação dinâmica (malloc/free) para exercitar o heap e imports
 *
 * Compilar em duas variantes:
 *   -O0 -g   (com símbolos, gabarito absoluto)
 *   -O2 -s   (otimizado, sem símbolos, contraste)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Modos de operação */
enum {
    MODE_NORMAL  = 0,
    MODE_VERBOSE = 1,
    MODE_QUIET   = 2
};

/* parse_args: loop + if/else + strcmp
 * Retorna 0 em sucesso, -1 em argumento inválido. */
static int parse_args(int argc, char **argv, int *mode)
{
    *mode = MODE_NORMAL;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "-v") == 0) {
            *mode = MODE_VERBOSE;
        } else if (strcmp(argv[i], "-q") == 0) {
            *mode = MODE_QUIET;
        } else {
            return -1;
        }
    }
    return 0;
}

/* process: switch com 4 casos (gera tabela de saltos no -O2)
 * Aloca um buffer, mede o tamanho e libera. */
static int process(int mode, const char *input)
{
    size_t len = strlen(input);
    char *buf = (char *)malloc(len + 1);
    if (buf == NULL) {
        return -1;
    }
    memcpy(buf, input, len + 1);

    int result;
    switch (mode) {
        case MODE_NORMAL:
            result = (int)len;
            break;
        case MODE_VERBOSE:
            result = (int)len * 2;
            break;
        case MODE_QUIET:
            result = 0;
            break;
        default:
            result = -1;
            break;
    }

    free(buf);
    return result;
}

/* report: loop com printf, usa operador ternário aninhado */
static void report(int mode, int result)
{
    const char *label = (mode == MODE_VERBOSE) ? "verbose"
                      : (mode == MODE_QUIET)   ? "quiet"
                      :                          "normal";

    for (int i = 0; i < 3; i++) {
        printf("[%s] result=%d (iter %d)\n", label, result, i);
    }
}

int main(int argc, char **argv)
{
    int mode = MODE_NORMAL;

    if (parse_args(argc, argv, &mode) != 0) {
        printf("usage: degrau0 [-v|-q]\n");
        return 1;
    }

    /* Chamada via ponteiro: impede inline mesmo em -O2,
     * forçando um salto indireto observável. */
    int (*fn)(int, const char *) = process;
    int result = fn(mode, "hello");

    report(mode, result);
    return 0;
}
