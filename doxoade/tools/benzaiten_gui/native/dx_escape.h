#ifndef DX_ESCAPE_H
#define DX_ESCAPE_H
#include <stddef.h>
/* Escapa JSON para embutir em string JS de aspas simples.
 * Retorna tamanho escrito, ou 0 se in==NULL ou buffer insuficiente. */
size_t dx_json_escape(const char* in, char* out, size_t out_cap);
#endif
