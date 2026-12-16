#include "unity.h"
#include "dx_escape.h"
#include <string.h>

void setUp(void) {}
void tearDown(void) {}

static void check(const char* in, const char* want) {
    char buf[256];
    size_t n = dx_json_escape(in, buf, sizeof(buf));
    TEST_ASSERT_NOT_EQUAL(0, n);
    TEST_ASSERT_EQUAL_STRING(want, buf);
}

void test_escape_plain(void)        { check("hello", "hello"); }
void test_escape_single_quote(void) { check("it's", "it\\'s"); }
void test_escape_backslash(void)    { check("a\\b", "a\\\\b"); }
void test_escape_newline(void)      { check("a\nb", "a\\nb"); }
void test_escape_json_payload(void) {
    check("{\"id\":\"x\",\"msg\":\"don't\"}",
          "{\\\"id\\\":\\\"x\\\",\\\"msg\\\":\\\"don\\'t\\\"}");
}
void test_overflow_returns_zero(void) {
    char buf[4];
    TEST_ASSERT_EQUAL(0, dx_json_escape("abcdef", buf, sizeof(buf)));
}
void test_null_input_returns_zero(void) {
    char buf[8];
    TEST_ASSERT_EQUAL(0, dx_json_escape(NULL, buf, sizeof(buf)));
}

int main(void) {
    UNITY_BEGIN();
    RUN_TEST(test_escape_plain);
    RUN_TEST(test_escape_single_quote);
    RUN_TEST(test_escape_backslash);
    RUN_TEST(test_escape_newline);
    RUN_TEST(test_escape_json_payload);
    RUN_TEST(test_overflow_returns_zero);
    RUN_TEST(test_null_input_returns_zero);
    return UNITY_END();
}