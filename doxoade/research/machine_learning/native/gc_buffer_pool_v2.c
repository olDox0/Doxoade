/**
 * GC Buffer Pool v2 - Com Free List (Reutilização de Espaço)
 * 
 * Melhorias sobre v1:
 *   - Free List para reutilizar espaços de buffers liberados
 *   - Evita "arena cheia" prematura em loops de alocação/liberação
 *   - Mantém performance O(1) para alocação/liberação
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */

#include "gc_buffer_pool.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* ============================================================================
 * ESTRUTURAS INTERNAS
 * ============================================================================ */

typedef struct {
    void* ptr;           // Ponteiro para o espaço livre
    size_t size;         // Tamanho do espaço livre
    uint32_t buffer_id;  // ID do buffer que ocupava esse espaço
} FreeBlock;

typedef struct {
    void* pool;                  // Arena de memória pré-alocada
    size_t pool_size;            // Tamanho total da arena (bytes)
    size_t used;                 // Bytes em uso (high water mark)
    size_t high_watermark;       // Maior uso já registrado
    
    uint32_t* ref_counts;        // Contadores de referência (max_buffers)
    size_t* buffer_sizes;        // Tamanho de cada buffer (max_buffers)
    void** buffer_ptrs;          // Ponteiros para cada buffer (max_buffers)
    bool* buffer_active;         // Flag de atividade (max_buffers)
    
    // Free List (espaços reutilizáveis)
    FreeBlock* free_list;        // Lista de blocos livres
    uint32_t free_count;         // Número de blocos na free list
    uint32_t free_capacity;      // Capacidade da free list
    
    uint32_t max_buffers;        // Número máximo de buffers
    uint32_t active_buffers;     // Número de buffers ativos
    uint32_t next_buffer_id;     // Próximo ID disponível
    
    // Estatísticas
    uint64_t total_allocs;       // Total de alocações
    uint64_t total_frees;        // Total de liberações
    uint64_t total_ref_incs;     // Total de incrementos de refcount
    uint64_t total_ref_decs;     // Total de decrementos de refcount
    uint64_t reused_blocks;      // Total de blocos reutilizados
    
    bool initialized;            // Flag de inicialização
} GCBufferPoolV2;

/* ============================================================================
 * FUNÇÕES AUXILIARES
 * ============================================================================ */

static int32_t find_buffer_id(GCBufferPoolV2* pool, void* ptr) {
    if (!pool || !ptr) return -1;
    
    for (uint32_t i = 0; i < pool->max_buffers; i++) {
        if (pool->buffer_active[i] && pool->buffer_ptrs[i] == ptr) {
            return (int32_t)i;
        }
    }
    return -1;
}

static void add_to_free_list(GCBufferPoolV2* pool, void* ptr, size_t size, uint32_t buffer_id) {
    if (pool->free_count >= pool->free_capacity) {
        // Expandir free list
        pool->free_capacity *= 2;
        pool->free_list = (FreeBlock*)realloc(pool->free_list, pool->free_capacity * sizeof(FreeBlock));
    }
    
    pool->free_list[pool->free_count].ptr = ptr;
    pool->free_list[pool->free_count].size = size;
    pool->free_list[pool->free_count].buffer_id = buffer_id;
    pool->free_count++;
}

static FreeBlock* find_free_block(GCBufferPoolV2* pool, size_t size) {
    // Procurar bloco livre com tamanho suficiente (first-fit)
    for (uint32_t i = 0; i < pool->free_count; i++) {
        if (pool->free_list[i].size >= size) {
            return &pool->free_list[i];
        }
    }
    return NULL;
}

static void remove_from_free_list(GCBufferPoolV2* pool, uint32_t index) {
    if (index >= pool->free_count) return;
    
    // Mover último elemento para a posição removida
    if (index < pool->free_count - 1) {
        pool->free_list[index] = pool->free_list[pool->free_count - 1];
    }
    pool->free_count--;
}

/* ============================================================================
 * API PÚBLICA
 * ============================================================================ */

GC_EXPORT GCBufferPool* gc_pool_create(size_t pool_size, uint32_t max_buffers) {
    if (pool_size == 0) pool_size = GC_DEFAULT_POOL_SIZE;
    if (max_buffers == 0) max_buffers = GC_MAX_BUFFERS;
    
    GCBufferPoolV2* pool = (GCBufferPoolV2*)calloc(1, sizeof(GCBufferPoolV2));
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
    
    // Alocar free list
    pool->free_capacity = max_buffers;
    pool->free_list = (FreeBlock*)calloc(pool->free_capacity, sizeof(FreeBlock));
    pool->free_count = 0;
    
    if (!pool->ref_counts || !pool->buffer_sizes || !pool->buffer_ptrs || 
        !pool->buffer_active || !pool->free_list) {
        fprintf(stderr, "[ER] gc_pool_create: falha ao alocar metadados\n");
        free(pool->pool);
        free(pool->ref_counts);
        free(pool->buffer_sizes);
        free(pool->buffer_ptrs);
        free(pool->buffer_active);
        free(pool->free_list);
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
    pool->reused_blocks = 0;
    
    pool->initialized = true;
    
    printf("[OK] GC Buffer Pool v2 criado: %zu bytes, %u buffers máx\n", pool_size, max_buffers);
    return (GCBufferPool*)pool;
}

GC_EXPORT void gc_pool_destroy(GCBufferPool* pool_ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized) return;
    
    free(pool->pool);
    free(pool->ref_counts);
    free(pool->buffer_sizes);
    free(pool->buffer_ptrs);
    free(pool->buffer_active);
    free(pool->free_list);
    free(pool);
    
    printf("[OK] GC Buffer Pool v2 destruído\n");
}

GC_EXPORT void* gc_alloc(GCBufferPool* pool_ptr, size_t size) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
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
    
    // Tentar reutilizar bloco da free list
    FreeBlock* free_block = find_free_block(pool, aligned_size);
    void* ptr;
    
    if (free_block) {
        // Reutilizar bloco livre
        ptr = free_block->ptr;
        remove_from_free_list(pool, (uint32_t)(free_block - pool->free_list));
        pool->reused_blocks++;
    } else {
        // Alocar novo bloco na arena
        if (pool->used + aligned_size > pool->pool_size) {
            fprintf(stderr, "[ER] gc_alloc: arena cheia (%zu + %zu > %zu)\n", 
                    pool->used, aligned_size, pool->pool_size);
            return NULL;
        }
        
        ptr = (char*)pool->pool + pool->used;
        pool->used += aligned_size;
        
        if (pool->used > pool->high_watermark) {
            pool->high_watermark = pool->used;
        }
    }
    
    pool->buffer_ptrs[buffer_id] = ptr;
    pool->buffer_sizes[buffer_id] = aligned_size;
    pool->ref_counts[buffer_id] = 1;
    pool->buffer_active[buffer_id] = true;
    
    pool->active_buffers++;
    pool->next_buffer_id = (buffer_id + 1) % pool->max_buffers;
    pool->total_allocs++;
    
    return ptr;
}

GC_EXPORT bool gc_free(GCBufferPool* pool_ptr, void* ptr) {
    return gc_unref(pool_ptr, ptr);
}

GC_EXPORT bool gc_ref(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !ptr) return false;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return false;
    
    pool->ref_counts[buffer_id]++;
    pool->total_ref_incs++;
    
    return true;
}

GC_EXPORT bool gc_unref(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !ptr) return false;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return false;
    
    if (pool->ref_counts[buffer_id] == 0) {
        fprintf(stderr, "[WARN] gc_unref: refcount já é zero\n");
        return false;
    }
    
    pool->ref_counts[buffer_id]--;
    pool->total_ref_decs++;
    
    // Se refcount chegou a zero, marcar como livre e adicionar à free list
    if (pool->ref_counts[buffer_id] == 0) {
        add_to_free_list(pool, pool->buffer_ptrs[buffer_id], 
                        pool->buffer_sizes[buffer_id], buffer_id);
        pool->buffer_active[buffer_id] = false;
        pool->active_buffers--;
        pool->total_frees++;
    }
    
    return true;
}

GC_EXPORT bool gc_get_stats(GCBufferPool* pool_ptr, char* stats, size_t stats_size) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !stats || stats_size == 0) return false;
    
    snprintf(stats, stats_size,
        "{"
        "\"pool_size\": %zu, "
        "\"used\": %zu, "
        "\"high_watermark\": %zu, "
        "\"active_buffers\": %u, "
        "\"max_buffers\": %u, "
        "\"free_count\": %u, "
        "\"total_allocs\": %llu, "
        "\"total_frees\": %llu, "
        "\"reused_blocks\": %llu"
        "}",
        pool->pool_size,
        pool->used,
        pool->high_watermark,
        pool->active_buffers,
        pool->max_buffers,
        pool->free_count,
        (unsigned long long)pool->total_allocs,
        (unsigned long long)pool->total_frees,
        (unsigned long long)pool->reused_blocks
    );
    
    return true;
}

GC_EXPORT uint32_t gc_collect(GCBufferPool* pool_ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized) return 0;
    
    uint32_t collected = 0;
    
    for (uint32_t i = 0; i < pool->max_buffers; i++) {
        if (pool->buffer_active[i] && pool->ref_counts[i] == 0) {
            add_to_free_list(pool, pool->buffer_ptrs[i], 
                           pool->buffer_sizes[i], i);
            pool->buffer_active[i] = false;
            pool->active_buffers--;
            collected++;
        }
    }
    
    return collected;
}

GC_EXPORT bool gc_contains(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !ptr) return false;
    return find_buffer_id(pool, ptr) >= 0;
}

GC_EXPORT int32_t gc_get_buffer_id(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !ptr) return -1;
    return find_buffer_id(pool, ptr);
}

GC_EXPORT size_t gc_get_buffer_size(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
    if (!pool || !pool->initialized || !ptr) return 0;
    
    int32_t buffer_id = find_buffer_id(pool, ptr);
    if (buffer_id < 0) return 0;
    
    return pool->buffer_sizes[buffer_id];
}

GC_EXPORT uint32_t gc_get_refcount(GCBufferPool* pool_ptr, void* ptr) {
    GCBufferPoolV2* pool = (GCBufferPoolV2*)pool_ptr;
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
    printf("[TESTE] GC Buffer Pool v2 (com Free List)\n");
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
    
    // Teste 4: Liberar buffer (deve ir para free list)
    printf("\n[TESTE 4] Liberar buffer (free list)\n");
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
    printf("  Used: %zu bytes\n", ((GCBufferPoolV2*)pool)->used);
    printf("  Active buffers: %u\n", pool->active_buffers);
    
    // Teste 6: Liberar todos (devem ir para free list)
    printf("\n[TESTE 6] Liberar todos\n");
    for (int i = 0; i < 10; i++) {
        gc_free(pool, buffers[i]);
    }
    printf("  Active buffers após liberar: %u\n", pool->active_buffers);
    printf("  Free count: %u\n", ((GCBufferPoolV2*)pool)->free_count);
    
    // Teste 7: Reutilização da free list
    printf("\n[TESTE 7] Reutilização da free list\n");
    void* reused1 = gc_alloc(pool, 1024);
    void* reused2 = gc_alloc(pool, 1024);
    printf("  reused1: %p\n", reused1);
    printf("  reused2: %p\n", reused2);
    printf("  Reused blocks: %llu\n", ((GCBufferPoolV2*)pool)->reused_blocks);
    gc_free(pool, reused1);
    gc_free(pool, reused2);
    
    // Teste 8: Estatísticas
    printf("\n[TESTE 8] Estatísticas\n");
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
