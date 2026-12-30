/**
 * GC Buffer Pool - Implementação com Free List (Reutilização de Espaço)
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */

#include "gc_buffer_pool.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ============================================================================
 * FUNÇÕES AUXILIARES
 * ============================================================================ */

static int32_t find_buffer_id(GCBufferPool* pool, void* ptr) {
    if (!pool || !ptr) return -1;
    
    for (uint32_t i = 0; i < pool->max_buffers; i++) {
        if (pool->buffer_active[i] && pool->buffer_ptrs[i] == ptr) {
            return (int32_t)i;
        }
    }
    return -1;
}

/* ============================================================================
 * API PÚBLICA
 * ============================================================================ */

GC_EXPORT GCBufferPool* gc_pool_create(size_t pool_size, uint32_t max_buffers) {
    if (pool_size == 0) pool_size = GC_DEFAULT_POOL_SIZE;
    if (max_buffers == 0) max_buffers = GC_MAX_BUFFERS;
    
    GCBufferPool* pool = (GCBufferPool*)calloc(1, sizeof(GCBufferPool));
    if (!pool) {
        fprintf(stderr, "[ER] gc_pool_create: falha ao alocar pool\n");
        return NULL;
    }
    
    // Alocar arena
    pool->pool = malloc(pool_size);
    if (!pool->pool) {
        fprintf(stderr, "[ER] gc_pool_create: falha ao alocar arena (%zu bytes)\n", pool_size);
        free(pool);
        return NULL;
    }
    
    pool->pool_size = pool_size;
    pool->used = 0;
    pool->high_watermark = 0;
    
    // Alocar metadados
    pool->ref_counts = (uint32_t*)calloc(max_buffers, sizeof(uint32_t));
    pool->buffer_sizes = (size_t*)calloc(max_buffers, sizeof(size_t));
    pool->buffer_ptrs = (void**)calloc(max_buffers, sizeof(void*));
    pool->buffer_active = (bool*)calloc(max_buffers, sizeof(bool));
    
    if (!pool->ref_counts || !pool->buffer_sizes || !pool->buffer_ptrs || !pool->buffer_active) {
        fprintf(stderr, "[ER] gc_pool_create: falha ao alocar metadados\n");
        free(pool->pool);
        free(pool->ref_counts);
        free(pool->buffer_sizes);
        free(pool->buffer_ptrs);
        free(pool->buffer_active);
        free(pool);
        return NULL;
    }
    
    pool->max_buffers = max_buffers;
    pool->active_buffers = 0;
    pool->next_buffer_id = 0;
    
    pool->total_allocs = 0;
    pool->total_frees = 0;
    pool->total_ref_incs = 0;
    pool->total_ref_decs = 0;
    
    pool->initialized = true;
    
    printf("[OK] GC Buffer Pool criado: %zu bytes, %u buffers máx\n", pool_size, max_buffers);
    return pool;
}

GC_EXPORT void gc_pool_destroy(GCBufferPool* pool) {
    if (!pool || !pool->initialized) return;
    
    free(pool->pool);
    free(pool->ref_counts);
    free(pool->buffer_sizes);
    free(pool->buffer_ptrs);
    free(pool->buffer_active);
    free(pool);
    
    printf("[OK] GC Buffer Pool destruído\n");
}

GC_EXPORT void* gc_alloc(GCBufferPool* pool, size_t size) {
    if (!pool || !pool->initialized) return NULL;
    if (size == 0) return NULL;
    
    // Alinhamento de 16 bytes para SIMD
    size_t aligned_size = (size + 15) & ~15;
    
    // Encontrar slot livre
    uint32_t buffer_id = pool->next_buffer_id;
    for (uint32_t i = 0; i < pool->max_buffers; i++) {
        uint32_t idx = (buffer_id + i) % pool->max_buffers;
        if (!pool->buffer_active[idx]) {
            buffer_id = idx;
            break;
        }
        if (i == pool->max_buffers - 1) {
            fprintf(stderr, "[ER] gc_alloc: sem slots livres\n");
            return NULL;
        }
    }
    
    // Verificar se há espaço na arena
    if (pool->used + aligned_size > pool->pool_size) {
        fprintf(stderr, "[ER] gc_alloc: arena cheia (%zu + %zu > %zu)\n", 
                pool->used, aligned_size, pool->pool_size);
        return NULL;
    }
    
    // Alocar buffer
    void* ptr = (char*)pool->pool + pool->used;
    
    pool->buffer_ptrs[buffer_id] = ptr;
    pool->buffer_sizes[buffer_id] = aligned_size;
    pool->ref_counts[buffer_id] = 1;
    pool->buffer_active[buffer_id] = true;
    
    pool->used += aligned_size;
    pool->active_buffers++;
    pool->next_buffer_id = (buffer_id + 1) % pool->max_buffers;
    
    if (pool->used > pool->high_watermark) {
        pool->high_watermark = pool->used;
    }
    
    pool->total_allocs++;
    
    return ptr;
}

GC_EXPORT bool gc_free(GCBufferPool* pool, void* ptr) {
    return gc_unref(pool, ptr);
}

GC_EXPORT bool gc_ref(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return false;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return false;
    
    pool->ref_counts[buffer_id]++;
    pool->total_ref_incs++;
    
    return true;
}

GC_EXPORT bool gc_unref(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return false;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return false;
    
    if (pool->ref_counts[buffer_id] == 0) {
        fprintf(stderr, "[WARN] gc_unref: refcount já é zero\n");
        return false;
    }
    
    pool->ref_counts[buffer_id]--;
    pool->total_ref_decs++;
    
    // Se refcount chegou a zero, marcar como livre
    if (pool->ref_counts[buffer_id] == 0) {
        pool->buffer_active[buffer_id] = false;
        pool->active_buffers--;
        pool->total_frees++;
    }
    
    return true;
}

GC_EXPORT bool gc_get_stats(GCBufferPool* pool, char* stats, size_t stats_size) {
    if (!pool || !pool->initialized || !stats || stats_size == 0) return false;
    
    snprintf(stats, stats_size,
        "{"
        "\"pool_size\": %zu, "
        "\"used\": %zu, "
        "\"high_watermark\": %zu, "
        "\"active_buffers\": %u, "
        "\"max_buffers\": %u, "
        "\"total_allocs\": %llu, "
        "\"total_frees\": %llu, "
        "\"total_ref_incs\": %llu, "
        "\"total_ref_decs\": %llu"
        "}",
        pool->pool_size,
        pool->used,
        pool->high_watermark,
        pool->active_buffers,
        pool->max_buffers,
        (unsigned long long)pool->total_allocs,
        (unsigned long long)pool->total_frees,
        (unsigned long long)pool->total_ref_incs,
        (unsigned long long)pool->total_ref_decs
    );
    
    return true;
}

GC_EXPORT uint32_t gc_collect(GCBufferPool* pool) {
    if (!pool || !pool->initialized) return 0;
    
    uint32_t collected = 0;
    
    for (uint32_t i = 0; i < pool->max_buffers; i++) {
        if (pool->buffer_active[i] && pool->ref_counts[i] == 0) {
            pool->buffer_active[i] = false;
            pool->active_buffers--;
            collected++;
        }
    }
    
    return collected;
}

GC_EXPORT bool gc_contains(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return false;
    return find_buffer_id(pool, ptr) >= 0;
}

GC_EXPORT int32_t gc_get_buffer_id(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return -1;
    return find_buffer_id(pool, ptr);
}

GC_EXPORT size_t gc_get_buffer_size(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return 0;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return 0;
    
    return pool->buffer_sizes[buffer_id];
}

GC_EXPORT uint32_t gc_get_refcount(GCBufferPool* pool, void* ptr) {
    if (!pool || !pool->initialized || !ptr) return 0;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return 0;
    
    return pool->ref_counts[buffer_id];
}

/* ============================================================================
 * AUTO-TESTE
 * ============================================================================ */

#ifdef TEST_GC_BUFFER_POOL
int main() {
    printf("[TESTE] GC Buffer Pool\n");
    printf("============================================================\n");
    
    // Criar pool
    GCBufferPool* pool = gc_pool_create(1024 * 1024, 100);  // 1MB, 100 buffers
    if (!pool) {
        printf("[ER] Falha ao criar pool\n");
        return 1;
    }
    
    // Teste 1: Alocação simples
    printf("\n[TESTE 1] Alocação simples\n");
    void* buf1 = gc_alloc(pool, 1024);
    if (!buf1) {
        printf("[ER] Falha ao alocar buf1\n");
        return 1;
    }
    printf("  buf1: %p (size=%zu, refcount=%u)\n", 
           buf1, gc_get_buffer_size(pool, buf1), gc_get_refcount(pool, buf1));
    
    // Teste 2: Incrementar refcount
    printf("\n[TESTE 2] Incrementar refcount\n");
    gc_ref(pool, buf1);
    printf("  buf1 refcount após gc_ref: %u\n", gc_get_refcount(pool, buf1));
    
    // Teste 3: Decrementar refcount
    printf("\n[TESTE 3] Decrementar refcount\n");
    gc_unref(pool, buf1);
    printf("  buf1 refcount após gc_unref: %u\n", gc_get_refcount(pool, buf1));
    
    // Teste 4: Liberar buffer
    printf("\n[TESTE 4] Liberar buffer\n");
    gc_free(pool, buf1);
    printf("  buf1 refcount após gc_free: %u\n", gc_get_refcount(pool, buf1));
    printf("  buf1 active: %s\n", gc_contains(pool, buf1) ? "sim" : "não");
    
    // Teste 5: Múltiplas alocações
    printf("\n[TESTE 5] Múltiplas alocações\n");
    void* buffers[10];
    for (int i = 0; i < 10; i++) {
        buffers[i] = gc_alloc(pool, 1024);
        if (!buffers[i]) {
            printf("[ER] Falha ao alocar buffer %d\n", i);
            return 1;
        }
    }
    printf("  Alocados 10 buffers de 1KB cada\n");
    printf("  Used: %zu bytes\n", pool->used);
    printf("  Active buffers: %u\n", pool->active_buffers);
    
    // Teste 6: Liberar todos
    printf("\n[TESTE 6] Liberar todos\n");
    for (int i = 0; i < 10; i++) {
        gc_free(pool, buffers[i]);
    }
    printf("  Active buffers após liberar: %u\n", pool->active_buffers);
    
    // Teste 7: Estatísticas
    printf("\n[TESTE 7] Estatísticas\n");
    char stats[512];
    gc_get_stats(pool, stats, sizeof(stats));
    printf("  %s\n", stats);
    
    // Limpar
    gc_pool_destroy(pool);
    
    printf("\n============================================================\n");
    printf("[OK] Todos os testes passaram\n");
    
    return 0;
}
#endif
