# Bus-in-the-loop pattern (Rust logic + C/C++ shim)

**Not a product.** Shows:

1. **Rust** — platform-free logic (`logic/`, `cargo test`)
2. **C/C++** — thin UART/HAL ports + vendor shims only
3. **Flipper** — early bus adapter (USB-UART) with the same framing
4. **PlatformIO native** — optional host link of the Rust staticlib + Unity ABI tests

Real firmware belongs in a **sibling repo**; copy this layout there.

```text
        cargo test / no_std logic (Rust)
                    │  C ABI
         ┌──────────┴──────────┐
         ▼                     ▼
  C/C++ uart_port_*      Vendor HAL / libs (C)
  (stdio / Serial / …)   until a Rust driver exists
         │
         ▼
  Flipper USB-UART / real MCU UART  ←→  peripheral
```

## Layout

| Path | Role |
|------|------|
| `logic/` | Rust `bus_loop_logic` (PING→PONG), C ABI, unit tests |
| `include/product_logic/line_protocol.h` | C header matching Rust FFI |
| `include/ports/uart_port.h` | Port interface (C) |
| `src/ports_host_stdio.cpp` | Host stdio shim |
| `src/ports_arduino_serial.cpp` | Example Arduino `Serial` shim (reference; not in `native` build) |
| `src/app_runner.cpp` | Poll UART → Rust logic → reply |
| `extra_script.py` | `cargo build --release` + link staticlib into PIO **native** |
| `host_uart_loop.py` | Same framing via Flipper USB-UART |
| `test/` | Unity tests against the linked Rust ABI |

## Commands

```bash
cd examples/bus_loop

# Logic (no board, no Flipper) — preferred day-to-day check
cargo test --manifest-path logic/Cargo.toml

# Optional: PlatformIO host env (needs `pio` on PATH + Rust)
pio test -e native
```

### On a real MCU (sibling product repo)

Cross-compile Rust for the core, link from C/C++ (or call from Rust `main`):

```bash
rustup target add thumbv7em-none-eabihf   # example for many Cortex-M4F
cargo build --release --no-default-features --target thumbv7em-none-eabihf --manifest-path logic/Cargo.toml
# then link target/thumbv7em-none-eabihf/release/libbus_loop_logic.a into your PIO/HAL build
```

`src/ports_arduino_serial.cpp` shows the **shape** of a C++ UART shim; point it at your board’s UART (or keep vendor C init and only expose `uart_port_*`).

### Flipper bus-in-the-loop

1. **GPIO → USB-UART Bridge** (TX/RX **13/14**, **GND**; 3.3 V).
2. Clamp to a module (or loopback) that speaks newline text.
3. From repo root:

```bash
mise run probe
python examples/bus_loop/host_uart_loop.py --port COMx
# type PING → expect PONG if something answers with this framing
```

## Hybrid rules of thumb

| Put in Rust | Put in C/C++ |
|-------------|--------------|
| Parsers, state machines, protocols | `uart_port_*`, GPIO glue |
| Anything you `cargo test` without HAL | Vendor Cube/IDF/Arduino libs until a Rust crate exists |
| `no_std` core for the device | Existing `.a` / SDK init you are not rewriting yet |

When a Rust `embedded-hal` driver appears, move that peripheral out of the C shim gradually.

## What to copy into a product repo

1. `logic/` + C ABI header  
2. Port / vendor shim for your MCU  
3. Real board + `cargo --target …` link step  
4. Keep Flipper for clamp/debug — do not grow this sample into the product

See [docs/pinouts.md](../../docs/pinouts.md) for wiring.
