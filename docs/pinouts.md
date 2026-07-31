# Pinouts and electrical limits

Authoritative references (prefer these if anything drifts):

- Flipper GPIO: [docs.flipper.net — GPIO & modules](https://docs.flipper.net/gpio-and-modules) / [zero/gpio-and-modules](https://docs.flipper.net/zero/gpio-and-modules)
- Tech specs: [Tech specs](https://docs.flipper.net/development/hardware/tech-specs)
- Wi-Fi Dev Board: [overview](https://developer.flipper.net/flipperzero/doxygen/dev_board.html), [schematics](https://docs.flipper.net/development/hardware/devboard-schematics), [CDN schematic PDF](https://cdn.flipperzero.one/Flipper_Zero_WI-FI_Module_V1_Schematic.PDF)
- App-specific wiring: [docs/apps/README.md](apps/README.md)

Orientation: **top edge of Flipper**, display facing you, USB-C to the **left**. Pin **1** is nearest the USB end; pin **18** is nearest the antenna end. Silkscreen on the case matches the labels below.

```text
USB ←  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18  → antenna
```

## Flipper Zero GPIO header

| Pin | Silkscreen | MCU / rail | Common roles |
|-----|------------|------------|--------------|
| 1 | `1` / 5V | +5 V rail | Power out (**off by default**) |
| 2 | A7 | PA7 | GPIO, SPI1 MOSI, DAP SWCLK alt |
| 3 | A6 | PA6 | GPIO, SPI1 MISO, DAP SWDIO alt |
| 4 | A4 | PA4 | GPIO, SPI1 NSS / CS, DAC |
| 5 | B3 | PB3 | GPIO, SPI1 SCK (often) |
| 6 | B2 | PB2 | GPIO |
| 7 | C3 | PC3 | GPIO |
| 8 | GND | Ground | |
| 9 | 3V3 | +3.3 V rail | Power out (**on by default**); also feeds microSD |
| 10 | SWC | PA14 | **SWCLK** (Flipper’s own debug / Dev Board) |
| 11 | GND | Ground | |
| 12 | SIO | PA13 | **SWDIO** (Flipper’s own debug / Dev Board) |
| 13 | TX | PA9 | USART1 TX (USB-UART Bridge, many UART apps) |
| 14 | RX | PA10 | USART1 RX |
| 15 | C1 | PC1 | GPIO, LPUART TX, I²C SDA (often) |
| 16 | C0 | PC0 | GPIO, LPUART RX, I²C SCL (often) |
| 17 | 16 / (varies) | Extra I/O (often lightly used) | Confirm on your unit’s silkscreen / app Help |
| 18 | GND | Ground | |

Peripheral mux is firmware/app-defined — **always open the FAP’s Help / pinout screen** before wiring. Series ~**51 Ω** resistors and ESD protection sit on the I/O lines (see Flipper hardware notes).

### Flipper electrical limits

| Limit | Value | Notes |
|-------|-------|-------|
| I/O logic level | **3.3 V CMOS** | STM32WB55 |
| Per digital pin source/sink | **≤ ~20 mA** | Do not drive motors, relays, or LEDs without drivers |
| Total I/O budget | Keep modest; docs cite **≤ ~5 W** aggregate from I/O or battery protection may trip | Prefer external supplies for anything hungry |
| +3.3 V (pin 9) | **≤ ~1.2 A** max load | Shared with **microSD** — brownouts during SD mount/FW update can corrupt the card if a module hangs on this rail |
| +5 V (pin 1) | **≤ ~1.2 A** max load | Enable via **GPIO → 5V on GPIO → ON**; sourced from battery or USB |
| 5 V on I/O pins | **Input-only tolerance** when pin is configured as input | **Not** 5 V tolerant as outputs — driving 5 V into an output can damage the MCU |
| Motors / inductive loads | **Forbidden** on GPIO/rails directly | Dedicated PSU + MOSFET/opto/relay — [shields.md](shields.md) |

Practical rules for this repo:

- Treat Flipper as a **logic controller**, not a PSU for actuators.
- Prefer pin **9** for small 3.3 V sensors; use an external regulator for ESP modules, radios, and anything with surge current.
- Expect pin **9** to glitch when the SD is remounted or during updates.

## Wi-Fi Developer Board (official)

ESP32-S2 backpack with Black Magic / CMSIS-DAP. Plugs onto the Flipper GPIO header and adds USB-C + its own breakouts for external targets.

### Where it attaches to the Flipper

| Flipper pin | Role when board is seated |
|-------------|---------------------------|
| **10** | SWCLK → Flipper MCU (debug the Flipper) |
| **12** | SWDIO → Flipper MCU |
| **13 / 14** | UART bridge / logs (Flipper ↔ board) |
| **9 / GND** | 3.3 V / ground (board may also take power from its USB-C) |

Those Flipper pins are **claimed** for the backpack session. GPIO apps that want SWD on 10/12 or UART on 13/14 must use alternates (**2/3**, **15/16**) or you must **unplug** the board. See [apps/README.md](apps/README.md) and [devboard.md](devboard.md).

### Board-side connectors (external target / host)

Exact silkscreen varies by revision; from the [V1 schematic](https://cdn.flipperzero.one/Flipper_Zero_WI-FI_Module_V1_Schematic.PDF) the module exposes (among others):

| Net / header idea | Purpose |
|-------------------|---------|
| SWCLK / SWDIO | Debug **external** ARM targets (Black Magic / DAP), separate from Flipper’s own SWD path |
| UART TX / RX | Serial to target or host tooling |
| JTAG group (TCK/TMS/TDI/TDO/… as routed) | Full JTAG where supported by firmware mode |
| Ext 3.3 V / GND | Target reference / light power — **do not** treat as a motor supply |
| USB-C | Host link + board power; Black Magic Wi-Fi AP or USB modes |
| BOOT / RESET | ESP32-S2 download / reboot (for `ufbt devboard_flash`) |

Host debug of the **Flipper** uses the board’s USB/Wi-Fi GDB server while SWD is wired through Flipper pins 10/12. Host debug of an **external** MCU uses the board’s own SWD/UART headers (schematic / silkscreen).

### Dev Board electrical / practical limits

| Topic | Guidance |
|-------|----------|
| Logic | **3.3 V** on SWD/UART toward Flipper and typical targets |
| Power | Prefer powering the board from **USB-C**; don’t lean on Flipper pin 9 for heavy extras stacked on the backpack |
| Current | Same rule as Flipper I/O: **logic only** on SWD/UART — no motors or fat loads through debug pins |
| Modes | Black Magic (Wi-Fi or USB) vs CMSIS-DAP (USB); switch in board web UI — [debug modes](https://developer.flipper.net/flipperzero/doxygen/dev_board_debug_modes.html) |
| Wi-Fi | Stock image is **debug firmware**, not Marauder; reflashing for RF tools is a separate profile |
| Stacking | With the board on, mechanical access to Flipper pins **2–7 / 15–16** is tighter — breakouts help |

## When both are in play

```text
PC --USB/Wi-Fi--> Dev Board --SWD 10/12--> Flipper MCU
                      \--UART 13/14--> Flipper logs

External target <-- GPIO apps on Flipper pins that the board is NOT using
                    (e.g. SPI 2–5, DAP on 2/3, UART on 15/16)
                 OR unplug board and use full header
```

Record attachment in `state/devboard.local.json` (`board_attached: true`) so `mise run probe` / agents remember pin claims.
