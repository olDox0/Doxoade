// doxoade/research/machine_learning/native/metalmetrics.h
#define METRICS_RING_SIZE 4096
#define METRICS_SAMPLE_HZ 100  // 100 amostras/segundo

typedef struct {
    uint64_t timestamp_us;
    float cpu_percent;
    float ram_mb;
    float ram_heap_mb;
    float ram_native_mb;
    float disk_read_kbps;
    float disk_write_kbps;
    uint32_t hot_location_hash;  // hash do file:line ativo
} MetricSample;

typedef struct {
    MetricSample samples[METRICS_RING_SIZE];
    volatile uint32_t head;
    volatile uint32_t tail;
    volatile bool running;
    // Thread handle...
} MetalMetrics;

// API
void metalmetrics_init(void);
void metalmetrics_shutdown(void);
void metalmetrics_get_summary(char* buffer, size_t len);
