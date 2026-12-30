/**
 * GC Buffer Pool - Garbage Collector para Buffers de ML
 * 
 * Arquitetura: Arena de memória pré-alocada com contagem de referência.
 * Objetivo: Eliminar overhead de alocação/liberação em loops críticos de ML.
 * 
 * Características:
 *   - Alocação O(1): apenas incrementa ponteiro
 *   - Liberação O(1): decrementa refcount, marca como livre se zero
 *   - Zero fragmentação: arena contígua
 *   - Previsível: sem pausas de GC
 *   - Thread-safe: com mutex (opcional)
 * 
 * Autor: Dionísio (Lab ML) + Hefesto (Metalcraft)
 * Data: 2026-12-28
 * Status: Implementação inicial
 */

#ifndef GC_BUFFER_POOL_H
#define GC_BUFFER_POOL_H

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>

#ifdef _WIN32
#define GC_EXPORT __declspec(dllexport)
#else
#define GC_EXPORT __attribute__((visibility("default")))
#endif

/* ============================================================================
 * CONSTANTES
 * ============================================================================ */

#define GC_MAX_BUFFERS 1024
#define GC_DEFAULT_POOL_SIZE (64 * 1024 * 1024)  // 64MB

/* ============================================================================
 * ESTRUTURAS DE DADOS
 * ============================================================================ */

typedef struct {
    void* pool;                  // Arena de memória pré-alocada
    size_t pool_size;            // Tamanho total da arena (bytes)
    size_t used;                 // Bytes em uso
    size_t high_watermark;       // Maior uso já registrado
    
    uint32_t* ref_counts;        // Contadores de referência (max_buffers)
    size_t* buffer_sizes;        // Tamanho de cada buffer (max_buffers)
    void** buffer_ptrs;          // Ponteiros para cada buffer (max_buffers)
    bool* buffer_active;         // Flag de atividade (max_buffers)
    
    uint32_t max_buffers;        // Número máximo de buffers
    uint32_t active_buffers;     // Número de buffers ativos
    uint32_t next_buffer_id;     // Próximo ID disponível
    
    // Estatísticas
    uint64_t total_allocs;       // Total de alocações
    uint64_t total_frees;        // Total de liberações
    uint64_t total_ref_incs;     // Total de incrementos de refcount
    uint64_t total_ref_decs;     // Total de decrementos de refcount
    
    bool initialized;            // Flag de inicialização
} GCBufferPool;

/* ============================================================================
 * API PÚBLICA
 * ============================================================================ */

/**
 * Cria um novo pool de buffers.
 * 
 * @param pool_size Tamanho da arena em bytes (0 = default 64MB)
 * @param max_buffers Número máximo de buffers (0 = default 1024)
 * @return Ponteiro para o pool, ou NULL se falhar
 */
GC_EXPORT GCBufferPool* gc_pool_create(size_t pool_size, uint32_t max_buffers);

/**
 * Destrói o pool e libera toda a memória.
 * 
 * @param pool Ponteiro para o pool
 */
GC_EXPORT void gc_pool_destroy(GCBufferPool* pool);

/**
 * Aloca um buffer do pool.
 * 
 * @param pool Ponteiro para o pool
 * @param size Tamanho do buffer em bytes
 * @return Ponteiro para o buffer, ou NULL se falhar
 */
GC_EXPORT void* gc_alloc(GCBufferPool* pool, size_t size);

/**
 * Libera um buffer (decrementa refcount).
 * Se refcount chegar a zero, marca como livre.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return true se liberou com sucesso, false se falhou
 */
GC_EXPORT bool gc_free(GCBufferPool* pool, void* ptr);

/**
 * Incrementa o contador de referência de um buffer.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return true se incrementou com sucesso, false se falhou
 */
GC_EXPORT bool gc_ref(GCBufferPool* pool, void* ptr);

/**
 * Decrementa o contador de referência de um buffer.
 * Se refcount chegar a zero, marca como livre.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return true se decrementou com sucesso, false se falhou
 */
GC_EXPORT bool gc_unref(GCBufferPool* pool, void* ptr);

/**
 * Obtém estatísticas do pool.
 * 
 * @param pool Ponteiro para o pool
 * @param stats Buffer para armazenar estatísticas (JSON)
 * @param stats_size Tamanho do buffer
 * @return true se obteve com sucesso, false se falhou
 */
GC_EXPORT bool gc_get_stats(GCBufferPool* pool, char* stats, size_t stats_size);

/**
 * Força coleta de buffers com refcount zero.
 * 
 * @param pool Ponteiro para o pool
 * @return Número de buffers coletados
 */
GC_EXPORT uint32_t gc_collect(GCBufferPool* pool);

/**
 * Verifica se um ponteiro pertence ao pool.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro a verificar
 * @return true se pertence ao pool, false caso contrário
 */
GC_EXPORT bool gc_contains(GCBufferPool* pool, void* ptr);

/**
 * Obtém o ID do buffer a partir do ponteiro.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return ID do buffer, ou -1 se não encontrado
 */
GC_EXPORT int32_t gc_get_buffer_id(GCBufferPool* pool, void* ptr);

/**
 * Obtém o tamanho de um buffer.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return Tamanho do buffer em bytes, ou 0 se não encontrado
 */
GC_EXPORT size_t gc_get_buffer_size(GCBufferPool* pool, void* ptr);

/**
 * Obtém o refcount de um buffer.
 * 
 * @param pool Ponteiro para o pool
 * @param ptr Ponteiro para o buffer
 * @return Refcount do buffer, ou 0 se não encontrado
 */
GC_EXPORT uint32_t gc_get_refcount(GCBufferPool* pool, void* ptr);

#endif // GC_BUFFER_POOL_H
