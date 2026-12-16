#include <stdio.h>
#include "fnv.h"

#define N_ITER 10000000ULL
#define SEED   0xDEADBEEFULL
#define MASK63 0x7FFFFFFFFFFFFFFFULL

int main(void) {
    uint64_t acc = SEED;
    for (uint64_t i = 0; i < N_ITER; i++) {
        acc = (acc + (i * 7) + 3) & MASK63;
    }
    uint64_t cs = checksum_from_int(acc);
    printf("checksum=0x%016llx\n", (unsigned long long)cs);
    return 0;
}
