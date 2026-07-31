# Logic Analyzer

**Catalog alias:** `logic_analyzer`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/logic_analyzer

## What it does

Captures digital channels and speaks the Openbench Logic Sniffer protocol so **PulseView** (or similar) on the PC can display traces.

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

User-selected GPIO inputs + GND. Assign channels in the app; keep voltages at **3.3 V** logic.

## With Wi-Fi board attached

Skip channels on **10/12/13/14** (backpack activity / contention). Use lower-number GPIOs or remove the board for a clean capture.
