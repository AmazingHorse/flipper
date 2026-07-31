# AVR ISP

**Catalog alias:** `avr_isp`  
**Category:** GPIO  
**Lab:** https://lab.flipper.net/apps/avr_isp

## What it does

Dump / flash AVR (and compatible) MCUs from SD, or act as an ISP programmer for **avrdude** over USB.

## Needs Wi-Fi Dev Board?

**No.**

## Pinout

Shown under the app’s wiring / help screen (MOSI, MISO, SCK, RESET, VCC, GND). Use that diagram as source of truth — do not guess from memory.

## With Wi-Fi board attached

Usually workable if ISP pins are outside **10/12/13/14**. For avrdude USB mode, the Flipper presents a CDC port while the app runs — close other serial tools first.

## Related

Wi-Fi Dev Board does **not** replace AVR ISP; different debug domain (ARM SWD vs AVR ISP).
