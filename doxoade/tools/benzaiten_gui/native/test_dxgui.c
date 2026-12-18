/*
 * Self-teste nativo para dxgui_win.c / dx_escape.c
 * Framework: Greatest (https://github.com/silentbicycle/greatest)
 * Build: gcc -O0 -g -o test_dxgui.exe test_dxgui.c dx_escape.c -I.
 * Run:   ./test_dxgui.exe
 */

#define GREATEST_USE_STDIO
#include "greatest.h"
#include "dx_escape.h"
#include <string.h>
#include <stdio.h>

/* ── T-NATIVE-1: Escape básico ─────────────────────────────────────────── */
TEST test_escape_basic(void) {
    char out[256];
    size_t len;

    /* Aspas duplas devem ser escapadas */
    len = dx_json_escape("{\"id\":\"dx_1\"}", out, sizeof(out));
    ASSERT_GT(len, 0);
    ASSERT_STR_CONTAINS(out, "\\\"");
    PASS();
}

/* ── T-NATIVE-2: Escape de payload já escapado (double-escape check) ─── */
TEST test_escape_already_escaped(void) {
    char out[512];
    size_t len;

    /* Este é o JSON que o Python _send_response já escapou:
       window.__dx_receive__('{"id":"dx_1","status":"success"}');
       Se dx_json_escape escapar novamente as barras, o JS quebra. */
    const char* pre_escaped = "{\"id\":\"dx_1\",\"status\":\"success\"}";
    len = dx_json_escape(pre_escaped, out, sizeof(out));
    ASSERT_GT(len, 0);

    /* Verificar que NÃO há double-escape: \\\\" seria erro */
    ASSERT_NULL(strstr(out, "\\\\"));
    PASS();
}

/* ── T-NATIVE-3: Payload real do HermesRouter ──────────────────────────── */
TEST test_escape_hermes_payload(void) {
    char out[1024];
    size_t len;

    /* Simula exatamente o que _send_response gera após safe_json */
    const char* hermes_json = "{\"id\":\"dx_1_otwadk\",\"status\":\"success\",\"payload\":{\"ts\":1702857600000,\"echo\":{\"msg\":\"init\"}}}";
    len = dx_json_escape(hermes_json, out, sizeof(out));
    ASSERT_GT(len, 0);

    /* O resultado deve ser JS-executável dentro de aspas simples:
       window.__dx_receive__('RESULTADO_AQUI');
       Portanto, NÃO deve conter aspas simples não-escapadas */
    const char* p = out;
    while (*p) {
        if (*p == '\'') {
            /* Aspas simples só são válidas se precedidas por backslash */
            if (p == out || *(p-1) != '\\') {
                FAILm("Unescaped single quote found in escaped output");
            }
        }
        p++;
    }
    PASS();
}

/* ── T-NATIVE-4: Buffer overflow protection ────────────────────────────── */
TEST test_escape_buffer_limit(void) {
    char out[16]; /* Buffer intencionalmente pequeno */
    size_t len;

    const char* long_json = "{\"id\":\"dx_1\",\"status\":\"success\",\"payload\":{\"data\":\"very long string that exceeds buffer\"}}";
    len = dx_json_escape(long_json, out, sizeof(out));

    /* Deve retornar 0 quando buffer é insuficiente */
    ASSERT_EQ(len, 0);
    PASS();
}

/* ── T-NATIVE-5: Null safety ───────────────────────────────────────────── */
TEST test_escape_null_safety(void) {
    char out[64];
    ASSERT_EQ(dx_json_escape(NULL, out, sizeof(out)), 0);
    ASSERT_EQ(dx_json_escape("test", NULL, sizeof(out)), 0);
    ASSERT_EQ(dx_json_escape("test", out, 0), 0);
    PASS();
}

/* ── Suite ──────────────────────────────────────────────────────────────── */
SUITE(suite_dx_escape) {
    RUN_TEST(test_escape_basic);
    RUN_TEST(test_escape_already_escaped);
    RUN_TEST(test_escape_hermes_payload);
    RUN_TEST(test_escape_buffer_limit);
    RUN_TEST(test_escape_null_safety);
}

/* ── Main ───────────────────────────────────────────────────────────────── */
int main(int argc, char **argv) {
    GREATEST_MAIN_BEGIN();
    RUN_SUITE(suite_dx_escape);
    GREATEST_MAIN_END();
}
