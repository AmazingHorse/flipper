# SPI Mem Manager

**Catalog alias:** `spi_mem_manager`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/spi_mem_manager

## What it does

Read / erase / write **25-series SPI flash** chips to/from SD.

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

Typical Flipper SPI header mapping (confirm in-app Help / wiring screen):

| Signal | Flipper pin (common) |
|--------|----------------------|
| SDO / MOSI | **2** |
| SDI / MISO | **3** |
| CS | **4** (or configurable) |
| SCK | **5** |
| 3V3 / GND | **9** / **11** (or other GND) |

Target flash must share ground; power from chip’s rail or Flipper 3V3 only if current is modest.

## With Wi-Fi board attached

Usually **OK** — backpack claims **10/12/13/14**, not the main SPI pins **2–5**. Still unplug if you see bus noise or odd CS behavior with a stacked board.
