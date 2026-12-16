#ifndef WORKLOADS_LIB_H
#define WORKLOADS_LIB_H

#include <stdint.h>

// Retorna o checksum FNV-1a 64 bits do resultado
uint64_t run_ptr_heavy(int m_nos, int n_passes);
uint64_t run_mem_bound(int tam, int tipo);
uint64_t run_streaming(int tam, int tipo);

#endif
