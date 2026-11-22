#include <stdio.h>
#include <stdlib.h>

__attribute__((noinline)) int switch_dense(int code)
{
    int multiplier;
    switch (code) {
        case 0:  multiplier = 10; break;
        case 1:  multiplier = 20; break;
        case 2:  multiplier = 30; break;
        case 3:  multiplier = 40; break;
        case 4:  multiplier = 50; break;
        default: multiplier = -1; break;
    }
    return multiplier;
}

__attribute__((noinline)) int switch_sparse(int code)
{
    int result;
    switch (code) {
        case 10:   result = 100; break;
        case 100:  result = 200; break;
        case 1000: result = 300; break;
        default:   result = 0;   break;
    }
    return result;
}

__attribute__((noinline)) int switch_fallthrough(int code)
{
    int acc = 0;
    switch (code) {
        case 1:
            acc += 10;
        case 2:
            acc += 20;
        case 3:
            acc += 30;
            break;
        default:
            acc = -1;
            break;
    }
    return acc;
}

int main(int argc, char **argv)
{
    int x = (argc > 1) ? atoi(argv[1]) : 2;
    printf("switch_dense(%d) = %d\n", x, switch_dense(x));
    printf("switch_sparse(100) = %d\n", switch_sparse(100));
    printf("switch_fallthrough(%d) = %d\n", x, switch_fallthrough(x));
    return 0;
}
