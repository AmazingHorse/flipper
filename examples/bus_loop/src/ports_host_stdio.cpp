#include "ports/uart_port.h"

#include <stdio.h>

void uart_port_write(const uint8_t *bytes, size_t length) {
  if (bytes == NULL || length == 0) {
    return;
  }
  fwrite(bytes, 1, length, stdout);
  fflush(stdout);
}

size_t uart_port_read(uint8_t *buffer, size_t capacity) {
  if (buffer == NULL || capacity == 0) {
    return 0;
  }
  int next_character = fgetc(stdin);
  if (next_character == EOF) {
    return 0;
  }
  buffer[0] = (uint8_t)next_character;
  return 1;
}
