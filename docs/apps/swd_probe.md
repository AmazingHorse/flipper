# SWD Probe

**Catalog alias:** `swd_probe`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/swd_probe

## What it does

On-device SWD helper: find SWDIO/SWCLK among GPIO pins, run `.swd` scripts, dump memory to SD — **no PC required**.

## Needs Wi-Fi Dev Board?

**No.** Standalone embdev tool. The Dev Board does not replace SWD Probe’s pin-scan / script dump workflow on *external* targets.

## Pinout

You choose two GPIO lines as SWDIO/SWCLK (plus GND). The app can bisect/scan pins — see in-app instructions and [g3gg0/flipper-swd_probe](https://github.com/g3gg0/flipper-swd_probe).

Scripts typically live under `/ext/swd/` on the SD card.

## With Wi-Fi board attached

- Pins **10** and **12** are driven by the backpack toward the Flipper MCU — **do not** include them in your probe set for an external target.
- Pins **13/14** are also claimed for board UART; avoid them as SWD candidates.
- Safe approach: probe among **2–7, 15–16** (and others shown free in Help), or unplug the board.

## Vs DAP Link / Dev Board

| Tool | Host needed? | Typical use |
|------|--------------|-------------|
| SWD Probe | No | Find pins, dump flash to SD in the field |
| DAP Link | Yes (PC) | Full GDB/OpenOCD on external target |
| Wi-Fi Dev Board | Yes | Debug the Flipper itself |
