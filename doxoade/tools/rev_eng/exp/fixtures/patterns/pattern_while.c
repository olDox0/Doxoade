#include <stdio.h>
#include <stdlib.h>

__attribute__((noinline)) int loop_simple(int n)
{
    int sum = 0;
    while (n > 0) {
        sum += n;
        n--;
    }
    return sum;
}

__attribute__((noinline)) int loop_with_break(int n, int limit)
{
    int sum = 0;
    while (n > 0) {
        if (sum >= limit) {
            break;
        }
        sum += n;
        n--;
    }
    return sum;
}

__attribute__((noinline)) int loop_do_while(int n)
{
    int count = 0;
    do {
        count += 2;
        n--;
    } while (n > 0);
    return count;
}

int main(int argc, char **argv)
{
    int n = (argc > 1) ? atoi(argv[1]) : 10;
    int lim = (argc > 2) ? atoi(argv[2]) : 25;
    printf("loop_simple(%d) = %d\n", n, loop_simple(n));
    printf("loop_with_break(%d, %d) = %d\n", n, lim, loop_with_break(n, lim));
    printf("loop_do_while(%d) = %d\n", n, loop_do_while(n));
    return 0;
}
