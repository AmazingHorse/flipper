#include "app_runner.h"

#include "ports/uart_port.h"
#include "product_logic/line_protocol.h"

#include <string.h>

static LineProtocol protocol_state;

void bus_loop_init(void) {
  line_protocol_init(&protocol_state);
  const char *banner = "bus_loop stub ready (send PING\\n)\n";
  uart_port_write((const uint8_t *)banner, strlen(banner));
}

void bus_loop_poll(void) {
  uint8_t input_chunk[32];
  char response[32];
  size_t bytes_read = uart_port_read(input_chunk, sizeof(input_chunk));
  for (size_t index = 0; index < bytes_read; ++index) {
    if (line_protocol_push_byte(
            &protocol_state, input_chunk[index], response, sizeof(response)
        )) {
      uart_port_write((const uint8_t *)response, strlen(response));
    }
  }
}
