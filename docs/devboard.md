# Wi-Fi Developer Board (official)

Hardware baseline for this workspace: Flipper Zero + official **Wi-Fi Dev Board** (ESP32-S2) running **Black Magic / CMSIS-DAP**.

## What you get when attached

Full Flipper + board pinout tables and limits: **[pinouts.md](pinouts.md)**.

| Flipper pin | Role |
|-------------|------|
| 10 | SWCLK |
| 12 | SWDIO |
| 13 / 14 | UART (logs / serial bridge to Flipper) |
| 9 / GND | 3.3V / ground (USB-C on the board can also power it) |

Host talks to the board over **USB** or **Wi-Fi**; the board debugs the Flipper STM32 over SWD. Modes: Black Magic (Wi-Fi or USB) or DAPLink/CMSIS-DAP (USB; switch in board web UI).

Docs: [Dev Board overview](https://developer.flipper.net/flipperzero/doxygen/dev_board.html), [debugging](https://developer.flipper.net/flipperzero/doxygen/dev_board_debugging_guide.html), [debug modes](https://developer.flipper.net/flipperzero/doxygen/dev_board_debug_modes.html), [firmware update](https://developer.flipper.net/flipperzero/doxygen/dev_board_fw_update.html).

## Pin claims

While `board_attached` is true, do **not** plan GPIO DAP Link / USB-UART-on-header workflows on pins 10/12/13/14 — the backpack owns them. Use the Dev Board as the probe instead.

Per-app detail (which tools still work with the backpack on): [docs/apps/README.md](apps/README.md).

Record attachment in `state/devboard.local.json` (see example in `state/`).

## Flash vs daily deploy

- Daily: `mise run deploy` — Flipper filesystem + host snippets only.
- Flash Black Magic: `mise run flash:devboard` (BOOT mode + pinned `ufbt`). Not part of daily deploy (avoids wasteful ESP writes).

Host GDB/OpenOCD/PulseView/avrdude usage: [host.md](host.md).
## Marauder / other images

Documented as a future profile only. Default remains Black Magic.
