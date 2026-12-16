#ifndef FNV_H
#define FNV_H

#include <stdint.h>
#include <stddef.h>

static uint64_t fnv1a_64(const uint8_t *data, size_t len) {
    uint64_t h = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < len; i++) {
        h ^= data[i];
        h *= 0x100000001b3ULL;
    }
    return h;
}

static uint64_t checksum_from_int(uint64_t v) {
    uint8_t buf[8];
    for (int i = 0; i < 8; i++) {
        buf[i] = (uint8_t)(v >> (8 * i)); /* little-endian */
    }
    return fnv1a_64(buf, 8);
}

#endif
