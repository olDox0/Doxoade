#include <stdio.h>
#include <stdlib.h>

__attribute__((noinline)) int for_canonical(int count)
{
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += (i * 3);
    }
    return total;
}

__attribute__((noinline)) int for_step(int start, int end, int step)
{
    int acc = 0;
    if (step <= 0) step = 1;
    for (int i = start; i < end; i += step) {
        acc += i;
    }
    return acc;
}

__attribute__((noinline)) int for_nested(int rows, int cols)
{
    int matrix_sum = 0;
    for (int r = 0; r < rows; r++) {
        for (int c = 0; c < cols; c++) {
            matrix_sum += (r + c);
        }
    }
    return matrix_sum;
}

int main(int argc, char **argv)
{
    int a = (argc > 1) ? atoi(argv[1]) : 10;
    int b = (argc > 2) ? atoi(argv[2]) : 30;
    printf("for_canonical(%d) = %d\n", a, for_canonical(a));
    printf("for_step(0, %d, 2) = %d\n", b, for_step(0, b, 2));
    printf("for_nested(4, 5) = %d\n", for_nested(4, 5));
    return 0;
}
