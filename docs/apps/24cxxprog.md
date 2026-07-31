# 24cxxprog

**Catalog alias:** `24cxxprog`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/24cxxprog

## What it does

Program **24Cxx I2C EEPROMs** (read / write / dump) from the Flipper GPIO header. Complements **SPI Mem Manager** (25-series SPI flash).

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

Confirm **Help / wiring** in the app before connecting. Typical I2C needs:

| Signal | Notes |
|--------|--------|
| SDA / SCL | App-selected GPIO pair |
| GND | Common with target |
| VCC | Chip rail or Flipper **3.3 V** only if current is modest |
| Pull-ups | Often required on SDA/SCL to 3.3 V |

Logic **3.3 V** only. Do not power EEPROMs from motor / 5 V rails through Flipper pins.

## With Wi-Fi board attached

Fine if SDA/SCL are not **10/12/13/14**. Remount or unplug the backpack if Help places the bus on claimed pins.
