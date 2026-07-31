# Dev boards, shields, and motor power

Inventory of Flipper GPIO add-ons. **No ready-made Flipper shield safely powers small motors.** Actuation needs a dedicated supply and switching/isolation; Flipper stays logic-only.

## Electrical limits (why motors are special)

- GPIO is **3.3V** logic; per-pin current is on the order of **~20 mA**—not a motor driver.
- Pin **1 (5V)** and pin **9 (3.3V)** are for light peripherals; 3.3V is shared with the SD card path—do not hang high-current loads there.
- **Never** wire motors (or inductive loads) directly to Flipper GPIO or Flipper power pins.

Official overview: [GPIO & modules](https://docs.flipper.net/gpio-and-modules). **Full pin tables + current/voltage limits:** [pinouts.md](pinouts.md).

## Official / first-party boards

| Board | Role | Motor-relevant? |
|-------|------|-----------------|
| [Wi-Fi Developer Board](https://developer.flipper.net/flipperzero/doxygen/dev_board.html) (ESP32-S2) | **Hardware baseline** — Black Magic / CMSIS-DAP; see [devboard.md](devboard.md) | **No** — embdev debug aid |
| [Video Game Module](https://docs.flipper.net/video-game-module) (RP2040) | Screen mirroring, IMU, RP2040 GPIO breakout; can run standalone Pico-like firmware | **Not a motor driver** — logic GPIO only; possible co-MCU for PWM later |
| [Proto Boards](https://flipper.net/products/proto-boards) | Blank PCBs that plug into Flipper GPIO | **Best official carrier** for mounting opto/MOSFET/terminals |

Schematics / pinouts: [Dev Board schematics](https://docs.flipper.net/development/hardware/devboard-schematics), [VGM GPIO](https://docs.flipper.net/video-game-module).

## Common third-party (mostly RF / embdev interconnect)

| Kind | Typical use | Motor-relevant? |
|------|-------------|-----------------|
| ESP32 Marauder / WiFi Multiboard / NRF24 (+ CC1101) “multi” boards | WiFi / 2.4 GHz / sub-GHz expansion | **No** |
| JTAG/SWD/SPI breakouts (e.g. [fred-corp](https://github.com/fred-corp/FlipperZero-JTAG-SWD-SPI-breakout)) | Debug and bus interconnect | **No** |
| Community pinout dumps ([UberGuidoZ GPIO](https://github.com/UberGuidoZ/Flipper/tree/main/GPIO)) | Reference | N/A |

These are useful for RF labs and embdev wiring; they are not actuator power stages.

## Motor power and isolation pattern (document now, build later)

Target architecture for small DC motors:

```text
Flipper GPIO (3.3V logic)
        |
        v
Optocoupler  --or--  relay module input (3.3V-compatible)
        |
        v
MOSFET / relay contact  <--- Dedicated motor PSU --->  Motor
```

### Rules of thumb

- **Dedicated motor PSU** sized for stall current; Flipper never supplies motor current.
- Prefer **optoisolation** or a **relay** when you want galvanic separation from the Flipper.
- Non-isolated logic-level MOSFET is acceptable for experiments if you accept a **common ground** and manage inductive kick (flyback diode across the motor).
- Cheap “Arduino” **opto-relay** boards are a reasonable first experiment if the input works at 3.3V (buffer with a transistor if not). Flipper toggles `IN` only; load side uses the motor PSU on COM/NO.
- Mount terminal blocks + opto/MOSFET on **official Proto Boards** so Flipper remains a hot-swap logic controller.
- Later option: use the **Video Game Module** RP2040 for PWM timing, still with an external motor driver—Flipper/VGM GPIO must not carry motor current.

### Out of scope until a build phase

PCB design, BOM ordering, and motor-control firmware are deferred until this inventory is enough and a concrete use case is chosen.
