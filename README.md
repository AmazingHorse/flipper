# Flipper monorepo

Personal workspace for Flipper Zero as an **embedded development aid**, while keeping stock features usable (IR, Sub-GHz, NFC/RFID, iButton, BadUSB, and the rest). This phase is documentation and inventory only—prefer existing firmware and Lab apps before writing custom FAPs.

## Intent

- **Primary**: pocket embdev bench (UART, SWD/JTAG, SPI/I2C, flash/program helpers).
- **Also in scope**: stock radios and IR remotes when useful.
- **Out of scope for now**: custom FAP/firmware work unless inventory shows a real gap; building motor/actuator hardware (patterns are documented only).

## Docs

| Doc | What it covers |
|-----|----------------|
| [docs/ecosystem.md](docs/ecosystem.md) | Stock + Lab embdev apps to prefer over reinventing |
| [docs/irdb.md](docs/irdb.md) | Selective Flipper-IRDB fetch (no full vendor tree) |
| [docs/shields.md](docs/shields.md) | Dev boards, shields, motor power / isolation notes |
| [AGENTS.md](AGENTS.md) | Rules for agents working in this repo |

## Toolchain

[`mise`](https://mise.jdx.dev/) is the source of truth for host tools when they appear. See [`mise.toml`](mise.toml). Agents may not see `mise` on PATH depending on shell init—still treat that file as authoritative.

## Layout

```
assets/infrared/   curated .ir picks you actually use (small)
.cache/            gitignored on-demand IRDB sparse clones
docs/              living inventory
```

## IRDB

Do **not** submodule the whole [Flipper-IRDB](https://github.com/logickworkshop/Flipper-IRDB). Pull folders/files on demand; see [docs/irdb.md](docs/irdb.md). A local `Flipper-IRDB-main/` zip extract (if present) is gitignored and user-managed—remove it when you no longer need it.
