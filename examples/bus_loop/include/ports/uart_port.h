#pragma once

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * Thin UART port — implement per platform (host stdio, Arduino Serial, STM32 HAL, …).
 * product_logic never includes HAL headers.
 */
void uart_port_write(const uint8_t *bytes, size_t length);
size_t uart_port_read(uint8_t *buffer, size_t capacity);

#ifdef __cplusplus
}
#endif
