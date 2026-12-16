#include "dx_escape.h"
#include <string.h>

size_t dx_json_escape(const char* in, char* out, size_t out_cap) {
    size_t o = 0;
    if (!in || !out || out_cap == 0) return 0;
    for (const unsigned char* p = (const unsigned char*)in; *p; ++p) {
        const char* rep = NULL;
        switch ((char)*p) {
            case '\\': rep = "\\\\"; break;
            case '\'': rep = "\\'";  break;
            case '"':  rep = "\\\""; break;
            case '\n': rep = "\\n";  break;
            case '\r': rep = "\\r";  break;
            case '\t': rep = "\\t";  break;
            default: break;
        }
        if (rep) {
            size_t n = strlen(rep);
            if (o + n + 1 > out_cap) return 0;
            memcpy(out + o, rep, n);
            o += n;
        } else {
            if (o + 2 > out_cap) return 0;
            out[o++] = (char)*p;
        }
    }
    out[o] = '\0';
    return o;
}
