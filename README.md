# Flipper monorepo

Personal workspace for Flipper Zero as an **embedded development aid**, centered on the official **Wi-Fi Dev Board** (Black Magic / CMSIS-DAP), while keeping stock features usable (IR, Sub-GHz, NFC/RFID, iButton, BadUSB, …).

## Intent

- **Primary**: pocket embdev bench + one-shot payload/sync of curated SD content and host debug config.
- **Hardware baseline**: Flipper + official Wi-Fi Dev Board.
- **Out of scope for now**: custom FAPs unless inventory shows a gap; motor shields (patterns only in docs).

## Quick start

```bash
mise install
mise run install
mise run host:bootstrap # openocd + avrdude + arm gdb (+ python deps check)
mise run help           # task list + examples
mise run probe          # read-only → state/inventory.json
mise run apps:fetch     # curated Lab FAPs for your API (.fap gitignored; re-fetch anytime)
mise run deploy         # host templates + USB hash-skip Flipper sync (no Dev Board flash)
```

Bulk first load: `mise run sync:sd -- E:\` (mounted SD root).  
Flash Dev Board Black Magic: hold BOOT, plug USB, `mise run flash:devboard`.

Fetch / search IR from upstream (not the local zip):

```bash
mise run irdb:search -- "LG 55LB870"
mise run irdb:fetch -- TVs/LG/LG_55LB870V_ZA.ir --curate
```

## Toolchain pins (mise + pip)

| Tool | Pin | Why |
|------|-----|-----|
| Python | **3.12.13** (`mise.toml`) | Stable Windows mise build used here; venv via mise |
| pyserial | **3.5** (`requirements.txt`) | Serial probe + Flipper CLI sync |
| ufbt | **0.2.6** (`requirements.txt`) | Official `devboard_flash` for Black Magic |
| openocd | **0.12.0-6** xPack (`mise.toml`) | CMSIS-DAP / Dev Board USB debug |
| avrdude | **8.1** (`mise.toml`) | AVR ISP FAP companion |
| gcc-arm-none-eabi | **13.3.Rel1** (`mise.toml`) | GDB + gcc for **target** firmware (not Flipper OFW) |

`mise` is source of truth even if an agent shell lacks mise hooks. Run `mise install` then `mise run host:bootstrap` once per machine/WSL. PulseView is a manual GUI install — see [docs/host.md](docs/host.md). Bump pins deliberately and update this table.

## Docs

| Doc | Covers |
|-----|--------|
| [examples/bus_loop](examples/bus_loop/README.md) | Pattern: Rust logic + C/C++ shim + Flipper UART |
| [docs/pinouts.md](docs/pinouts.md) | Full GPIO map (from poster), field clamp harness, Dev Board, limits |
| [docs/apps/README.md](docs/apps/README.md) | Per-app guides: Wi-Fi board need + pinout |
| [docs/deploy.md](docs/deploy.md) | Probe, deploy, sync, IRDB fetch, write minimization |
| [docs/host.md](docs/host.md) | Host bootstrap (mise), OpenOCD/GDB, PulseView, avrdude, WSL |
| [docs/devboard.md](docs/devboard.md) | Wi-Fi Dev Board pins, flash vs daily sync |
| [docs/ecosystem.md](docs/ecosystem.md) | Stock + Lab embdev apps |
| [docs/irdb.md](docs/irdb.md) | Selective IRDB policy |
| [docs/shields.md](docs/shields.md) | Boards / motor isolation notes |
| [AGENTS.md](AGENTS.md) | Agent rules |

## Layout

```
assets/infrared/     curated .ir (from irdb:fetch --curate)
payload/ext/         other SD payload (apps, …)
host/templates/      debug snippets → host/generated/
examples/bus_loop/   PlatformIO pattern sample (logic + ports + Flipper UART)
state/               inventory (gitignored live files)
tools/               probe, sync, irdb_fetch
.cache/              sparse IRDB clone (gitignored)
```

## Policies

- USB daily sync with **MD5 skip**; SD mount for bulk; **no default deletes**; Dev Board flash is explicit.
- Do not commit `Flipper-IRDB-main/`, `.cache/`, or `state/inventory.json`.
- Prefer existing Lab/stock tools over new FAPs.
