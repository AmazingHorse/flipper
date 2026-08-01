#include "app_runner.h"

/**
 * Native / host runner. Excluded from Arduino envs (see platformio.ini).
 */
int main(void) {
  bus_loop_init();
  for (;;) {
    bus_loop_poll();
  }
}
