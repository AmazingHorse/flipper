#include "app_runner.h"
#include "ports/uart_port.h"

#include <Arduino.h>

void uart_port_write(const uint8_t *bytes, size_t length) {
  if (bytes == NULL || length == 0) {
    return;
  }
  Serial.write(bytes, length);
}

size_t uart_port_read(uint8_t *buffer, size_t capacity) {
  if (buffer == NULL || capacity == 0) {
    return 0;
  }
  size_t bytes_copied = 0;
  while (bytes_copied < capacity && Serial.available() > 0) {
    buffer[bytes_copied++] = (uint8_t)Serial.read();
  }
  return bytes_copied;
}

void setup() {
  Serial.begin(115200);
  while (!Serial) {
    /* Leonardo / native-USB boards */
  }
  bus_loop_init();
}

void loop() {
  bus_loop_poll();
}
