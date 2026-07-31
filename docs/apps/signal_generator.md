# Signal Generator

**Catalog alias:** `signal_generator`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/signal_generator

## What it does

Drives GPIO outputs with configurable digital patterns (test clocks, bit-banged stimuli).

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

Whatever output pin(s) you select in the app + GND. Stay within pin current limits; never drive motors directly ([shields.md](../shields.md)).

## With Wi-Fi board attached

Do not toggle **10/12/13/14** as outputs — you will fight the backpack. Pick other GPIOs.
