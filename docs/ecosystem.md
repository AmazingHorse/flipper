# Ecosystem inventory

Prefer these existing capabilities before writing custom Flipper apps. Firmware choice (official OFW vs Momentum/Unleashed/etc.) is open; Lab FAP API versions must match—rebuild with [uFBT](https://github.com/flipperdevices/flipperzero-ufbt) on mismatch.

## Stock firmware (always available)

| Capability | Where | Notes |
|------------|-------|-------|
| USB-UART Bridge | Main Menu → GPIO | USB↔UART converter; **3.3V**; TX/RX on pins 13/14 |
| GPIO Manual Control | Main Menu → GPIO | Toggle individual pins for quick checks |
| 5V on GPIO | Main Menu → GPIO | Enables pin 1 5V; light peripherals only |
| Infrared | Infrared app | Pair with curated remotes / IRDB picks |
| Sub-GHz | Sub-GHz app | |
| NFC / 125 kHz RFID / iButton | respective apps | |
| BadUSB | BadUSB app | |
| Bluetooth remote | BLE remote | |

Official GPIO overview: [docs.flipper.net — GPIO & modules](https://docs.flipper.net/gpio-and-modules).

## Embdev Lab apps (prefer / wrap / don't reinvent)

| Need | App | Link |
|------|-----|------|
| On-device UART console | UART Terminal | [lab](https://lab.flipper.net/apps/uart_terminal) |
| ARM SWD/JTAG via PC (CMSIS-DAP) | DAP Link | [lab](https://lab.flipper.net/apps/dap_link) |
| Standalone SWD probe / dump / scripts | SWD Probe | [lab](https://lab.flipper.net/apps/swd_probe), [source](https://github.com/g3gg0/flipper-swd_probe) |
| 25-series SPI flash R/W | SPI Mem Manager | [lab](https://lab.flipper.net/apps/spi_mem_manager) |
| SPI interact | SPI Terminal | [lab](https://lab.flipper.net/apps/flipper_spi_terminal) |
| I2C scan / R/W | i2c Tools | [lab](https://lab.flipper.net/apps/i2ctools) |
| AVR dump / flash / ISP for avrdude | AVR ISP | [lab](https://lab.flipper.net/apps/avr_isp) |
| ESP chip flash from device | ESP Flasher | [lab](https://lab.flipper.net/apps/esp_flasher) |
| Logic capture → PulseView | Logic Analyzer | [lab](https://lab.flipper.net/apps/logic_analyzer) |
| GPIO explorer / reader / signal gen | various GPIO apps | see [awesome list GPIO](https://github.com/123fzero/flipper-zero-awesome#gpio) |
| I2C 24Cxx EEPROM | 24cxxprog | [lab](https://lab.flipper.net/apps/24cxxprog) |
| Advanced IR remotes | XRemote | [lab](https://lab.flipper.net/apps/flipper_xremote) |

Host-side companions (OpenOCD + GDB, avrdude, PulseView): **[host.md](host.md)**.
## Pinout and module references

- [UberGuidoZ Flipper GPIO](https://github.com/UberGuidoZ/Flipper/tree/main/GPIO) — community pinouts and module notes
- [fred-corp JTAG/SWD/SPI breakout](https://github.com/fred-corp/FlipperZero-JTAG-SWD-SPI-breakout) — embdev interconnect, not actuators

## Boards and shields

See [shields.md](shields.md) for Wi-Fi Dev Board, Video Game Module, proto boards, third-party RF boards, and motor power / isolation patterns.

## Lab apps (curated payload)

Without the Wi-Fi Dev Board, this repo ships an embdev GPIO pack (DAP Link, SWD Probe, UART/SPI/I2C tools, etc.):

```bash
python tools/probe.py
python tools/apps_fetch.py          # downloads FAPs matching inventory API (87.1 on OFW 1.4.3)
python tools/apps_fetch.py --search uart
python tools/sync_flipper.py        # hash-skip sync to /ext/apps/...
```

Manifest: [`payload/apps.toml`](../payload/apps.toml). **Per-app Wi-Fi board / pinout guides:** [docs/apps/README.md](apps/README.md). See also [docs/deploy.md](deploy.md).

