# Agent guidance

## Purpose

This repo tracks Flipper Zero workflow for embedded development aid and related assets. Prefer documenting and wrapping **existing** stock/Lab tools over inventing new FAPs or vendoring large upstream trees.

## Do

- Read [README.md](README.md), [docs/ecosystem.md](docs/ecosystem.md), [docs/irdb.md](docs/irdb.md), and [docs/shields.md](docs/shields.md) before proposing new apps or hardware.
- Keep IR remotes you care about under `assets/infrared/` only (small curated set).
- Put on-demand IRDB clones under `.cache/` (gitignored).
- Treat [`mise.toml`](mise.toml) as the toolchain declaration even if `mise` is missing from the agent shell.
- Ask before adding heavy vendor trees, submodules, or firmware forks.

## Do not

- Commit `Flipper-IRDB-main/`, full Flipper-IRDB clones, or other bulk dumps.
- Delete `Flipper-IRDB-main/` unless the user explicitly asks (user-managed cleanup).
- Drive motors or heavy loads from Flipper GPIO/rails in designs; document isolation + dedicated PSU instead (see [docs/shields.md](docs/shields.md)).
- Implement custom FAPs or PCB designs unless the user asks after the inventory gap is clear.
- Invent pinouts or electrical limits—link official docs / UberGuidoZ when needed.

## Scope reminders

- Stock features (IR, Sub-GHz, NFC, RFID, iButton, BadUSB, Bluetooth) stay relevant; do not ignore them for embdev-only tunnel vision.
- Motor/actuator hardware: inventory and patterns only until the user opens a build phase.
