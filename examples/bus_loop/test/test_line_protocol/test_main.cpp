#include <unity.h>

#include "product_logic/line_protocol.h"

#include <string.h>

void setUp(void) {}
void tearDown(void) {}

static void feed_string(LineProtocol *protocol, const char *text, char *out, size_t out_cap) {
  out[0] = '\0';
  for (size_t index = 0; text[index] != '\0'; ++index) {
    if (line_protocol_push_byte(protocol, (uint8_t)text[index], out, out_cap)) {
      return;
    }
  }
}

void test_ping_produces_pong(void) {
  LineProtocol protocol;
  line_protocol_init(&protocol);
  char response[32];
  feed_string(&protocol, "PING\n", response, sizeof(response));
  TEST_ASSERT_EQUAL_STRING("PONG\n", response);
}

void test_ping_crlf_produces_pong(void) {
  LineProtocol protocol;
  line_protocol_init(&protocol);
  char response[32];
  feed_string(&protocol, "PING\r\n", response, sizeof(response));
  TEST_ASSERT_EQUAL_STRING("PONG\n", response);
}

void test_unknown_line_is_ignored(void) {
  LineProtocol protocol;
  line_protocol_init(&protocol);
  char response[32] = "KEEP";
  int produced = 0;
  const char *text = "NOPE\n";
  for (size_t index = 0; text[index] != '\0'; ++index) {
    if (line_protocol_push_byte(
            &protocol, (uint8_t)text[index], response, sizeof(response)
        )) {
      produced = 1;
    }
  }
  TEST_ASSERT_FALSE(produced);
}

int main(void) {
  UNITY_BEGIN();
  RUN_TEST(test_ping_produces_pong);
  RUN_TEST(test_ping_crlf_produces_pong);
  RUN_TEST(test_unknown_line_is_ignored);
  return UNITY_END();
}
