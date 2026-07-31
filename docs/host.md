# Host companions

PC-side tools that pair with Flipper apps / the Wi-Fi Dev Board. Snippets under `host/generated/` are produced by `mise run deploy:host` (from `host/templates/`). **Do not** put this Flipper project inside personal dotfiles — keep it as its own repo.

## Bootstrap (cross-platform)

`mise` installs the CLI companions the same way on **Windows, macOS, and Linux (including WSL)**:

```bash
mise trust          # once per clone if needed
mise install        # python + openocd + avrdude + gcc-arm-none-eabi
mise run host:bootstrap   # mise install + pip deps + strict PATH check
mise run host:check       # re-check anytime
```

Pins live in [`mise.toml`](../mise.toml) (aliases → GitHub/xPack releases). Entering the repo with mise hooks activated puts `openocd`, `avrdude`, and `arm-none-eabi-*` on `PATH`.

| Tool | Role | Via |
|------|------|-----|
| **openocd** | CMSIS-DAP / Dev Board USB debug | `github:xpack-dev-tools/openocd-xpack` **0.12.0-6** |
| **avrdude** | AVR ISP FAP companion | `github:avrdudes/avrdude` **8.1** |
| **arm-none-eabi-gdb** (+ gcc) | GDB for targets; build ARM firmware for devices you probe/flash | `gcc-arm-none-eabi` **13.3.Rel1** |
| **python / ufbt / pyserial** | probe, sync, Dev Board Black Magic flash | `requirements.txt` |
| **PulseView** | Logic Analyzer GUI | **manual** (not in mise) — see below |

## OpenOCD + GDB (Wi-Fi Dev Board / DAP Link)

| Path | Role |
|------|------|
| Dev Board Black Magic (Wi-Fi) | GDB target often `192.168.4.1:2345` — see `host/generated/vscode/launch.json` |
| Dev Board CMSIS-DAP (USB) | `openocd -f host/generated/openocd/cmsis-dap-flipper.cfg` then attach GDB |
| DAP Link FAP | Flipper as CMSIS-DAP probe for *external* MCUs (unplug Dev Board; pins **10/12**) |

```bash
openocd -f host/generated/openocd/cmsis-dap-flipper.cfg
arm-none-eabi-gdb   # then target extended-remote … per Dev Board docs
```

Official: [Dev Board debugging](https://developer.flipper.net/flipperzero/doxygen/dev_board_debugging_guide.html).

## PulseView (Logic Analyzer FAP) — GUI, optional

Not bootstrapped by mise (desktop app / OS packages):

| Host | Install hint |
|------|----------------|
| Windows | [sigrok downloads](https://sigrok.org/wiki/Downloads) or `winget search pulseview` |
| Linux / WSL2 (+ WSLg) | `sudo apt install pulseview` |
| macOS | `brew install --cask pulseview` |

Keep capture channels off Wi-Fi board pins **10/12/13/14** when attached — [logic_analyzer.md](apps/logic_analyzer.md).

## avrdude (AVR ISP FAP)

```bash
avrdude -c <programmer> -p <mcu> -P <port> -U flash:w:firmware.hex:i
```

Confirm `-c` / `-P` from the FAP Help. Port often matches Flipper USB CDC (`mise run probe`).

## What “compile” means here

Default workflow: **build firmware for external targets** on the host, then **monitor / flash / debug** them with Flipper Lab apps (DAP Link, AVR ISP, ESP Flasher, …) or the **Wi-Fi Dev Board** as a CMSIS-DAP / Black Magic probe.

Compiling **Flipper OFW** or custom FAPs is out of the daily path — only if you deliberately implement something *on* the Flipper (`ufbt` for FAPs). Prefer stock/Lab apps first.

## WSL notes (target firmware builds)

- Prefer **WSL/Linux** when target toolchains or build systems are happier there; Windows is fine for probe, sync, OpenOCD/GDB attach, and avrdude.
- Run **`mise install`** *inside* WSL so Linux builds of openocd / arm-none-eabi are used (do not call Windows `.exe` tools from a Linux shell).
- Same repo `mise.toml` pins apply; mise selects the OS-appropriate release asset.
- USB from WSL: attach Flipper / Dev Board with [usbipd-win](https://learn.microsoft.com/en-us/windows/wsl/connect-usb) when the programmer must be visible to Linux.

## Daily regen

```bash
mise run probe
mise run deploy:host    # refreshes host/generated/* from inventory
```

See also [devboard.md](devboard.md), [deploy.md](deploy.md).
