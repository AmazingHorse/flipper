# UART Terminal

**Catalog alias:** `uart_terminal`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/uart_terminal

## What it does

Interactive serial terminal on the Flipper screen (baud selectable). Complements stock **GPIO → USB-UART Bridge** (which bridges header UART to the PC).

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

Common defaults (confirm in app):

| Port | TX (Flipper → target RX) | RX (Flipper ← target TX) |
|------|--------------------------|---------------------------|
| USART | **13** | **14** |
| LPUART | **15** | **16** |

Always common **GND**. Logic **3.3 V** only.

Stock USB-UART Bridge uses the same **13/14** pair when you want the PC to own the session instead of the on-device UI.

## With Wi-Fi board attached

- **13/14** are used by the backpack for Flipper logs / VCP — expect conflict if you also wire a target there.
- Switch the app to **15/16** if available, or unplug the board for a clean USART session on 13/14.
