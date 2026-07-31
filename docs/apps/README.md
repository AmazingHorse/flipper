# Curated app guides

Guides for FAPs listed in [`payload/apps.toml`](../payload/apps.toml). **None of these apps require the Wi-Fi Dev Board.** The board is an alternate (often better) debug path for the Flipper itself; when it is plugged onto the GPIO header it **claims pins** that several apps also want.

## Quick matrix

| App | Needs Wi-Fi board? | With board attached | Guide |
|-----|--------------------|---------------------|-------|
| DAP Link | No (board is an *alternative* probe) | Avoid SWD on **10/12** and UART on **13/14**; use board to debug Flipper, or unplug board to probe external targets | [dap_link](dap_link.md) |
| SWD Probe | No | Prefer free pins; **10/12** are busy | [swd_probe](swd_probe.md) |
| UART Terminal | No | Prefer **15/16** (LPUART) or unplug board; **13/14** busy | [uart_terminal](uart_terminal.md) |
| SPI Mem Manager | No | Usually fine (SPI on **2–6**); leave board on if those pins free | [spi_mem_manager](spi_mem_manager.md) |
| SPI Terminal | No | Same as SPI Mem | [flipper_spi_terminal](flipper_spi_terminal.md) |
| i2c Tools | No | Check in-app bus pins; avoid conflict with board if shared | [i2ctools](i2ctools.md) |
| AVR ISP | No | Uses ISP GPIO set — confirm Help; board usually OK if not sharing those pins | [avr_isp](avr_isp.md) |
| ESP Flasher | No | UART to ESP — prefer **15/16** if board on **13/14** | [esp_flasher](esp_flasher.md) |
| Logic Analyzer | No | Pick channels away from **10/12/13/14** if board on | [logic_analyzer](logic_analyzer.md) |
| Signal Generator | No | Same — avoid claimed pins | [signal_generator](signal_generator.md) |
| GPIO Reader | No | Shows all pins; **10/12/13/14** reflect backpack if attached | [gpio_reader](gpio_reader.md) |
| 24cxxprog | No | Check in-app I2C pins; avoid **10/12/13/14** if board on | [24cxxprog](24cxxprog.md) |
| XRemote | No | IR only — backpack irrelevant | [flipper_xremote](flipper_xremote.md) |

## Pins the Wi-Fi Dev Board claims

Full header tables and current/voltage limits: **[pinouts.md](../pinouts.md)**.

When the official backpack is seated (set `board_attached: true` in `state/devboard.local.json`):

| Pin | Board role | Impact |
|-----|------------|--------|
| **10** | SWCLK → Flipper MCU | DAP Link “pins 10/12” mode and SWD Probe on those pads conflict |
| **12** | SWDIO → Flipper MCU | same |
| **13** | UART TX (logs / VCP) | Stock USB-UART Bridge / UART Terminal default USART |
| **14** | UART RX | same |
| 9 / GND | 3V3 / ground | Shared power/ref |

See [devboard.md](../devboard.md) for Black Magic / DAP modes on the board itself.

## Mental model

```text
No board:
  Flipper GPIO apps  --wires-->  external target
  (DAP Link = PC talks to Flipper USB, Flipper bit-bangs target SWD)

Board attached:
  PC --USB/Wi-Fi--> Dev Board --SWD 10/12--> Flipper MCU
  External-target GPIO apps must use pins the backpack is not driving
  (or remove the backpack for that session)
```

Always re-check **Config → Help / Pinout** inside each FAP — firmware updates can change defaults. All logic is **3.3 V**.
