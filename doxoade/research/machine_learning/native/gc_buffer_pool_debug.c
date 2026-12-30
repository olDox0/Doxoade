/**
 * GC Buffer Pool v2 - Com Free List (DEBUG VERSION)
 * 
 * Versão com logging detalhado da Free List para diagnóstico.
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 */

#include "gc_buffer_pool.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define DEBUG_GC 1  // Ativar logs de debug

/* ============================================================================
 * ESTRUTURAS INTERNAS
 * ============================================================================ */

typedef struct {
    void* ptr;
    size_t size;
    uint32_t buffer_id;
} FreeBlock;

typedef struct {
    void* pool;
    size_t pool_size;
    size_t used;
    size_t high_watermark;
    
    uint32_t* ref_counts;
    size_t* buffer_sizes;
    void** buffer_ptrs;
    bool* buffer_active;
    
    // Free List
    FreeBlock* free_list;
    uint32_t free_count;
    uint32_t free_capacity;
    
    uint32_t max_buffers;
    uint32_t active_buffers;
    uint32_t next_buffer_id;
    
    uint64_t total_allocs;
    uint64_t total_frees;
    uint64_t total_ref_incs;
    uint64_t total_ref_decs;
    uint64_t reused_blocks;
    
    bool initialized;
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
        pool->free_capacity *= 2;
        pool->free_list = (FreeBlock*)realloc(pool->free_list, pool->free_capacity * sizeof(FreeBlock));
    }
    
    pool->free_list[pool->free_count].ptr = ptr;
    pool->free_list[pool->free_count].size = size;
    pool->free_list[pool->free_count].buffer_id = buffer_id;
    pool->free_count++;
    
#if DEBUG_GC
    printf("[DEBUG] add_to_free_list: ptr=%p, size=%zu, free_count=%u\n", ptr, size, pool->free_count);
#endif
}

static FreeBlock* find_free_block(GCBufferPoolV2* pool, size_t size) {
    for (uint32_t i = 0; i < pool->free_count; i++) {
        if (pool->free_list[i].size >= size) {
#if DEBUG_GC
            printf("[DEBUG] find_free_block: found at index %u, size=%zu >= %zu\n", 
                   i, pool->free_list[i].size, size);
#endif
            return &pool->free_list[i];
        }
    }
#if DEBUG_GC
    printf("[DEBUG] find_free_block: no block found for size=%zu, free_count=%u\n", size, pool->free_count);
#endif
    return NULL;
}

static void remove_from_free_list(GCBufferPoolV2* pool, uint32_t index) {
    if (index >= pool->free_count) return;
    
    if (index < pool->free_count - 1) {
        pool->free_list[index] = pool->free_list[pool->free_count - 1];
    }
    pool->free_count--;
    
#if DEBUG_GC
    printf("[DEBUG] remove_from_free_list: index=%u, new free_count=%u\n", index, pool->free_count);
#endif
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
    
    pool->pool = malloc(pool_size);
    if (!pool->pool) {
        fprintf(stderr, "[ER] gc_pool_create: falha ao alocar arena (%zu bytes)\n", pool_size);
        free(pool);
        return NULL;
    }
    
    pool->pool_size = pool_size;
    pool->used = 0;
    pool->high_watermark = 0;
    
    pool->ref_counts = (uint32_t*)calloc(max_buffers, sizeof(uint32_t));
    pool->buffer_sizes = (size_t*)calloc(max_buffers, sizeof(size_t));
    pool->buffer_ptrs = (void**)calloc(max_buffers, sizeof(void*));
    pool->buffer_active = (bool*)calloc(max_buffers, sizeof(bool));
    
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
    
    printf("[OK] GC Buffer Pool v2 DEBUG criado: %zu bytes, %u buffers máx\n", pool_size, max_buffers);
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
    
    size_t aligned_size = (size + 15) & ~15;
    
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
    
    FreeBlock* free_block = find_free_block(pool, aligned_size);
    void* ptr;
    
    if (free_block) {
        ptr = free_block->ptr;
        remove_from_free_list(pool, (uint32_t)(free_block - pool->free_list));
        pool->reused_blocks++;
#if DEBUG_GC
        printf("[DEBUG] gc_alloc: REUSING block ptr=%p, size=%zu\n", ptr, aligned_size);
#endif
    } else {
        if (pool->used + aligned_size > pool->pool_size) {
            fprintf(stderr, "[ER] gc_alloc: arena cheia (%zu + %zu > %zu), free_count=%u\n", 
                    pool->used, aligned_size, pool->pool_size, pool->free_count);
            return NULL;
        }
        
        ptr = (char*)pool->pool + pool->used;
        pool->used += aligned_size;
        
        if (pool->used > pool->high_watermark) {
            pool->high_watermark = pool->used;
        }
#if DEBUG_GC
        printf("[DEBUG] gc_alloc: NEW block ptr=%p, size=%zu, used=%zu\n", ptr, aligned_size, pool->used);
#endif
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
    
    if (pool->ref_counts[buffer_id] == 0) {
#if DEBUG_GC
        printf("[DEBUG] gc_unref: buffer_id=%d, adding to free list\n", buffer_id);
#endif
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
