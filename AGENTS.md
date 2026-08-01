# Agent guidance

## Purpose

Flipper Zero workspace for embdev aid, curated SD payloads, and official **Wi-Fi Dev Board** (Black Magic) workflows. Prefer existing stock/Lab tools; keep writes minimal.

## Do

- Read [README.md](README.md), [docs/deploy.md](docs/deploy.md), [docs/devboard.md](docs/devboard.md), [docs/pinouts.md](docs/pinouts.md), [docs/apps/README.md](docs/apps/README.md), [docs/ecosystem.md](docs/ecosystem.md), [docs/irdb.md](docs/irdb.md), [docs/shields.md](docs/shields.md), [examples/bus_loop/README.md](examples/bus_loop/README.md).
- Run `mise run probe` before deploy-related work; use `state/inventory.json` instead of re-guessing ports.
- Curate IR via `mise run irdb:search` / `mise run irdb:fetch -- <path> --curate` (upstream → `.cache/` → `assets/infrared/`). Never treat `Flipper-IRDB-main/` as the source of truth.
- Hash-skip sync only; no default deletes; do not flash Dev Board unless the user asks (`flash:devboard`).
- Respect pinned versions in `mise.toml` / `requirements.txt` / README. Host CLIs: `mise run host:bootstrap` (openocd, avrdude, arm gdb) — see [docs/host.md](docs/host.md).
- Prefer WSL/Linux when building **target** firmware (MCUs you flash/debug via Flipper or the Wi-Fi Dev Board). Flipper OFW/FAP builds are rare — only when implementing something on-device; prefer Lab/stock apps. Same `mise.toml` pins apply inside WSL after `mise install`.
- When `board_attached`, treat pins 10/12/13/14 as claimed by the backpack (see [docs/pinouts.md](docs/pinouts.md)).
- Product firmware lives in **sibling repos**. Prefer **Rust for platform-free logic** and **C/C++ for UART/HAL/vendor shims** until a Rust driver exists. `examples/bus_loop/` is the pattern stub only.

## Do not

- Commit `Flipper-IRDB-main/`, `.cache/`, `state/inventory.json`, or `state/*.local.json`.
- Delete `Flipper-IRDB-main/` unless the user asks.
- Copy IR remotes from the local zip dump into `assets/` — always remote-fetch.
- Drive motors from Flipper GPIO/rails; see [docs/shields.md](docs/shields.md) and [docs/pinouts.md](docs/pinouts.md).
- Invent pinouts; use [docs/pinouts.md](docs/pinouts.md) and official docs.

## Scope reminders

- Stock radios/IR stay in scope.
- Motor hardware: docs only until a build phase.
- `examples/bus_loop/` demonstrates bus-in-the-loop + port stubs; ship products elsewhere.
