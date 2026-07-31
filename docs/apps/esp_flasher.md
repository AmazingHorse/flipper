# ESP Flasher

**Catalog alias:** `esp_flasher`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/esp_flasher

## What it does

Flash Espressif chips from files on the Flipper SD (UART download mode), without a PC in the loop for the flash step.

## Needs Wi-Fi Dev Board?

**No.** (Do not confuse with flashing the *official Wi-Fi Dev Board’s own* ESP32-S2 — that uses `mise run flash:devboard` / `ufbt devboard_flash` on the PC.)

## Pinout

UART to the ESP (TX/RX/GND, often boot/strap lines). Confirm in-app wiring. Prefer a dedicated 3.3 V supply for the ESP module.

## With Wi-Fi board attached

- If the flasher defaults to **13/14**, switch to **15/16** or unplug the backpack (board owns 13/14).
- Flashing an external ESP ≠ using the backpack’s Black Magic firmware.
