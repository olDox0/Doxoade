/* pattern_if.c — Fixture #1: estrutura if/else simples
 *
 * Objetivo: validar que o Defaultier reconhece o padrão de
 * "nó com 2 sucessores que convergem para um merge point"
 * e emite um if/else válido em C.
 */
#include <stdio.h>
#include <stdlib.h>

__attribute__((noinline)) int classify(int x)
{
    int result;
    if (x > 0) {
        result = 1;
    } else {
        result = 0;
    }
    return result;
}

__attribute__((noinline)) int classify_verbose(int x)
{
    int result;
    if (x > 0) {
        result = x * 2;
        result = result + 1;
    } else if (x < 0) {
        result = x * -2;
        result = result - 1;
    } else {
        result = 0;
    }
    return result;
}

__attribute__((noinline)) int classify_nested(int x, int y)
{
    int result;
    if (x > 0) {
        if (y > 0) {
            result = 1;
        } else {
            result = 2;
        }
    } else {
        if (y > 0) {
            result = 3;
        } else {
            result = 4;
        }
    }
    return result;
}

int main(int argc, char **argv)
{
    int x = (argc > 1) ? atoi(argv[1]) : 5;
    int y = (argc > 2) ? atoi(argv[2]) : -3;
    printf("classify(%d) = %d\n", x, classify(x));
    printf("classify_verbose(%d) = %d\n", x, classify_verbose(x));
    printf("classify_nested(%d, %d) = %d\n", x, y, classify_nested(x, y));
    return 0;
}
