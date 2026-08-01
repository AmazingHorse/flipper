#pragma once

/**
 * C ABI for Rust `bus_loop_logic` (see logic/).
 * Implement UART/HAL in C/C++; keep product logic in Rust.
 */

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

typedef struct LineProtocol {
  char line_buffer[64];
  size_t line_length;
} LineProtocol;

void line_protocol_init(LineProtocol *protocol);

int line_protocol_push_byte(
    LineProtocol *protocol,
    uint8_t byte,
    char *out_response,
    size_t out_response_capacity
);

#ifdef __cplusplus
}
#endif
