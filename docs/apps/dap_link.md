# DAP Link

**Catalog alias:** `dap_link`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/dap_link

## What it does

Turns the Flipper into a **CMSIS-DAP** probe (SWD/JTAG + optional USB-UART). Host tools (OpenOCD, pyOCD, IDE debuggers) talk to the Flipper over USB; the Flipper drives the **target** MCU on the GPIO header.

## Needs Wi-Fi Dev Board?

**No.** DAP Link is the stand-in *before* you have the backpack — Flipper becomes the probe for **external** ARM boards.

| Goal | Prefer |
|------|--------|
| Debug / flash an **external** target | DAP Link (this app), board **off** or using non-conflicting pin set |
| Debug / flash the **Flipper itself** | Wi-Fi Dev Board (Black Magic / CMSIS-DAP) — do **not** use DAP Link for that |

## Pinout (Flipper → target)

Configurable in-app (see Help). Common sets:

| Mode | SWCLK / TCK | SWDIO / TMS | Notes |
|------|-------------|-------------|-------|
| Default-ish | **2** (PA7) | **3** (PA6) | Best when Wi-Fi board is attached (10/12 free of *your* target wiring — board still owns 10/12 electrically) |
| Alternate | **10** | **12** | **Conflicts with Wi-Fi Dev Board** — unplug backpack |

UART (VCP) options commonly:

| USART | TX | RX |
|-------|----|----|
| USART1 | **13** | **14** | Conflicts with Dev Board UART |
| LPUART1 | **15** | **16** | Prefer when backpack is on |

Also share **GND**; power the target from its own supply or Flipper 3V3 only if the load is tiny.

## With Wi-Fi board attached

- Do **not** select SWD pins **10/12** for an external target — those lines are the board’s path into the Flipper MCU.
- Prefer SWD on **2/3** and UART on **15/16**, or remove the backpack for a clean DAP Link session.
- To debug the Flipper firmware, ignore this app and use the backpack ([devboard.md](../devboard.md)).

## Host side

See generated OpenOCD / VS Code snippets under `host/generated/` after `mise run deploy:host`. For DAP Link as CMSIS-DAP, use OpenOCD `interface/cmsis-dap.cfg` against the Flipper USB device (not the backpack) when this app is running.
