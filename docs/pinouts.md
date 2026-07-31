# Pinouts and electrical limits

Authoritative references (prefer these if anything drifts):

- Visual diagram in-repo: [`flipperzeropinout.jpg`](flipperzeropinout.jpg) (community pinout poster — agent-readable tables below mirror it)
- Flipper GPIO: [docs.flipper.net — GPIO & modules](https://docs.flipper.net/gpio-and-modules)
- Tech specs: [Tech specs](https://docs.flipper.net/development/hardware/tech-specs)
- Wi-Fi Dev Board: [overview](https://developer.flipper.net/flipperzero/doxygen/dev_board.html), [schematics](https://docs.flipper.net/development/hardware/devboard-schematics), [CDN schematic PDF](https://cdn.flipperzero.one/Flipper_Zero_WI-FI_Module_V1_Schematic.PDF)
- App-specific wiring: [docs/apps/README.md](apps/README.md)

Orientation: **top edge of Flipper**, display facing you, USB-C to the **left**. Pin **1** nearest USB; pin **18** nearest antenna.

```text
USB ←  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18  → antenna

Physical: two staggered rows of holes on the top edge (see flipperzeropinout.jpg).
```

Peripheral mux is firmware/app-defined — **always open the FAP’s Help / pinout screen** before wiring. Series ~**51 Ω** and ESD protection sit on I/O lines.

---

## Agent-readable GPIO map (from `flipperzeropinout.jpg`)

Legend columns match the poster: EXTI · Timer · ADC · Comparator · I2C · UART · SPI · SWD · other.

### Pins 1–8

| Pin | Primary | EXTI | Timer | ADC | Comparator | I2C | UART | SPI | SWD / notes |
|-----|---------|------|-------|-----|------------|-----|------|-----|-------------|
| **1** | **+5V** | — | — | — | — | — | — | — | Power out ≤~1.2 A fused; **off by default** (enable in GPIO menu) |
| **2** | **PA7** | EXTI 7 | TIM1.1N, TIM17.1 | ADC1.12 | COMP2 OUT | I2C3.SCL | — | SPI1.MOSI | DAP SWCLK alt |
| **3** | **PA6** | EXTI 6 *(Down key)* | TIM1.BKIN, TIM16.1 | ADC1.11 | — | — | LPUART1.CTS | SPI1.MISO | DAP SWDIO alt |
| **4** | **PA4** | EXTI 4 | LPTIM2.OUT | ADC1.9 | COMP1 IN−, COMP2 IN− | — | — | SPI1.CS | |
| **5** | **PB3** | EXTI 3 *(OK key)* | TIM2.2 | — | COMP2 IN− | — | USART1.DE/RTS | SPI1.SCK | **SWO** |
| **6** | **PB2** | EXTI 2 *(NFC shared)* | LPTIM1.OUT | — | COMP1 IN+ | I2C3.SMBA | — | SPI1.CS (alt) | |
| **7** | **PC3** | EXTI 3 *(Up key)* | LPTIM1.ETR, LPTIM2.ETR | ADC1.4 | — | — | — | — | |
| **8** | **GND** | — | — | — | — | — | — | — | Ground |

### Pins 9–18

| Pin | Primary | EXTI | Timer | ADC | Comparator | I2C | UART | SPI | SWD / notes |
|-----|---------|------|-------|-----|------------|-----|------|-----|-------------|
| **9** | **+3.3V** | — | — | — | — | — | — | — | Power out ≤~1.2 A; **on by default**; shared with microSD |
| **10** | **PA14** | EXTI 14 | LPTIM1.OUT | — | — | — | — | — | **SWCLK** (Flipper debug / Dev Board) |
| **11** | **GND** | — | — | — | — | — | — | — | Ground |
| **12** | **PA13** | EXTI 13 *(Back key)* | — | — | — | — | — | — | **SWDIO** (Flipper debug / Dev Board) |
| **13** | **PB6** | EXTI 6 *(Down key)* | LPTIM1.ETR | — | COMP2 IN+ | — | **USART1.TX** | — | Also **MCO** |
| **14** | **PB7** | EXTI 7 | LPTIM1.IN2, TIM1.BKIN | — | COMP2 IN− | — | **USART1.RX** | — | |
| **15** | **PC1** | EXTI 1 *(Sub-GHz shared)* | LPTIM1.OUT | ADC1.2 | — | **I2C3.SDA** | **LPUART1.TX** | — | |
| **16** | **PC0** | EXTI 0 | LPTIM1.IN1, LPTIM2.IN1 | ADC1.1 | — | **I2C3.SCL** | **LPUART1.RX** | — | ADC / scope apps often use this |
| **17** | **PB14** | EXTI 14 | TIM1.2N | — | — | I2C3.SDA *(1 kΩ pull-up to 5 V)* | — | — | **iButton / 1-Wire**; treat carefully with 5 V pull-up |
| **18** | **GND** | — | — | — | — | — | — | — | Ground |

### Shared with Flipper internals (poster notes)

| Pin | Conflict risk |
|-----|----------------|
| 3, 5, 7, 12, 13 | Button EXTI lines (Down / OK / Up / Back) — external drive can fight UI |
| 6 | NFC |
| 15 | Sub-GHz |
| 17 | iButton + **5 V** pull-up path — not a general 3.3 V GPIO |

Prefer **2–4, 8–11, 14, 16, 18** for clean lab clamps when possible; still confirm per-app Help.

---

## Field harness (no Dev Board) — what to pack

Goal: Flipper in a bag + **clamp onto pads / headers / IC legs** for SWD, UART, SPI, I2C without soldering every time.

### Hardware kit (recommended)

| Item | Why |
|------|-----|
| **Dupont M–M and M–F** jumpers (20–30 cm), mixed colors | Header ↔ header / breadboard |
| **Mini-grabbers / test clips** (logic-analyzer style, ≥8) | Clamp onto pins, vias, resistor legs |
| **Dupont ↔ grabber pigtails** (or crimp your own) | Flipper hole → clip in one motion |
| Optional: **SWD breakout / Tag-Connect** adapter for ARM targets | Faster than freehand SWD |
| Optional: **solderless breadboard** + short jumpers | Module bring-up on a table |

Do **not** rely on alligator clips alone for SWD (too sloppy). Grabbers or a proper SWD plug are worth it.

### Color convention (suggested — label your bag)

| Color | Signal | Flipper pins (no backpack) |
|-------|--------|----------------------------|
| Black | GND | **8**, **11**, or **18** (use one; clip target GND) |
| Red | 3V3 (only if target is tiny / intentionally powered from Flipper) | **9** |
| Orange | 5V (rare; enable in menu; most targets use own PSU) | **1** |
| Yellow | SWCLK | **10** (or DAP alt **2**) |
| Green | SWDIO | **12** (or DAP alt **3**) |
| Blue | UART TX (Flipper → target RX) | **13** USART or **15** LPUART |
| White | UART RX (Flipper ← target TX) | **14** USART or **16** LPUART |
| Grey / brown | SPI MOSI / MISO / SCK / CS | **2 / 3 / 5 / 4** |
| Purple | I2C SDA / SCL | **15 / 16** (pull-ups on target or bus) |

### Minimum “always useful” lead set

Make up **pre-bundled** pigtails (Flipper Dupont end → grabber):

1. **GND** ×2 (target + spare)
2. **SWD** — SWCLK + SWDIO + GND (DAP Link / SWD Probe defaults **10/12** when board is off)
3. **UART** — TX + RX + GND (**13/14**; or **15/16** if you prefer LPUART)
4. **SPI** — MOSI + MISO + SCK + CS + GND (**2/3/5/4**)
5. **I2C** — SDA + SCL + GND (**15/16**) + know you may need pull-ups
6. Optional **3V3** lead — only for tiny sensors; else power the DUT from its own supply

That covers: ARM debug, serial consoles, flash chips, EEPROMs, and most breakout modules.

### Workflow without Dev Board

```text
PC --USB--> Flipper (DAP Link / UART Bridge / Lab FAP)
               |
               +-- grabbers --> target SWD / UART / SPI / I2C + GND
```

| Job | App | Clamp wires |
|-----|-----|-------------|
| Debug / flash ARM target | DAP Link or SWD Probe | SWCLK, SWDIO, GND (+ optional SWO on **5**) |
| Serial console | UART Terminal or stock USB-UART Bridge | TX, RX, GND |
| SPI flash | SPI Mem / SPI Terminal | MOSI, MISO, SCK, CS, GND, 3V3 if needed |
| I2C / 24Cxx | i2c Tools / 24cxxprog | SDA, SCL, GND (+ pull-ups) |
| AVR ISP | AVR ISP | per in-app Help |
| ESP serial flash | ESP Flasher | UART + BOOT/EN per Help |
| Sniff / capture | Logic Analyzer | CH + GND; stay ≤3.3 V |

When the **Wi-Fi Dev Board is on**, leave **10/12/13/14** alone for external clamps — use DAP **2/3**, UART **15/16**, SPI **2–5**. See below.

---

## Flipper electrical limits

| Limit | Value | Notes |
|-------|-------|-------|
| I/O logic level | **3.3 V CMOS** | STM32WB55 |
| Per digital pin source/sink | **≤ ~20 mA** | No motors/relays/LEDs without drivers |
| +3.3 V (pin 9) | **≤ ~1.2 A** | Shared with **microSD** — brownouts can corrupt SD |
| +5 V (pin 1) | **≤ ~1.2 A** | Enable via **GPIO → 5V on GPIO → ON** |
| 5 V on I/O | Input tolerance only when configured as input | **Not** 5 V-safe as outputs; pin **17** has 5 V pull-up — special |
| Motors / inductive | **Forbidden** on GPIO/rails | [shields.md](shields.md) |

Practical rules:

- Flipper = **logic probe / controller**, not DUT PSU for anything hungry.
- Always common **GND** before signal clips.
- Prefer DUT’s own regulator; use pin **9** only for tiny 3.3 V loads.

---

## Wi-Fi Developer Board (official)

ESP32-S2 backpack with Black Magic / CMSIS-DAP. Plugs onto the Flipper GPIO header; also has breakouts for **external** ARM targets.

### Where it attaches to the Flipper

| Flipper pin | Role when board is seated |
|-------------|---------------------------|
| **10** | SWCLK → Flipper MCU |
| **12** | SWDIO → Flipper MCU |
| **13 / 14** | UART bridge / logs |
| **9 / GND** | 3.3 V / ground (board may also take USB-C power) |

GPIO apps that want those pins for an **external** DUT must use alternates (**2/3**, **15/16**) or **unplug** the board. [apps/README.md](apps/README.md), [devboard.md](devboard.md).

### Board-side connectors (external target / host)

From the [V1 schematic](https://cdn.flipperzero.one/Flipper_Zero_WI-FI_Module_V1_Schematic.PDF) (silkscreen varies):

| Net / header | Purpose |
|--------------|---------|
| SWCLK / SWDIO | Debug **external** ARM (separate from Flipper’s 10/12 path) |
| UART TX / RX | Serial to target or host |
| JTAG group | Where firmware mode supports it |
| Ext 3.3 V / GND | Reference / light power — not a motor supply |
| USB-C | Host + board power |
| BOOT / RESET | ESP32-S2 download (`flash:devboard`) |

### Dev Board limits

| Topic | Guidance |
|-------|----------|
| Logic | **3.3 V** |
| Power | Prefer board **USB-C** |
| Modes | Black Magic (Wi-Fi/USB) vs CMSIS-DAP (USB) — web UI |
| Stacking | Mechanical access to Flipper **2–7 / 15–16** is tighter — breakouts help |

## When both are in play

```text
PC --USB/Wi-Fi--> Dev Board --SWD 10/12--> Flipper MCU
                      \--UART 13/14--> Flipper logs

External DUT <-- Grabbers on Flipper pins board is NOT using
                 (SPI 2–5, DAP 2/3, UART 15/16)
              OR unplug board and use full header / 10/12 SWD
```

Record attachment in `state/devboard.local.json` (`board_attached: true`).
