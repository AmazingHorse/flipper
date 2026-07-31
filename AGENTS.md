# Agent guidance

## Purpose

Flipper Zero workspace for embdev aid, curated SD payloads, and official **Wi-Fi Dev Board** (Black Magic) workflows. Prefer existing stock/Lab tools; keep writes minimal.

## Do

- Read [README.md](README.md), [docs/deploy.md](docs/deploy.md), [docs/devboard.md](docs/devboard.md), [docs/ecosystem.md](docs/ecosystem.md), [docs/irdb.md](docs/irdb.md), [docs/shields.md](docs/shields.md).
- Run `mise run probe` before deploy-related work; use `state/inventory.json` instead of re-guessing ports.
- Curate IR via `mise run irdb:search` / `mise run irdb:fetch -- <path> --curate` (upstream → `.cache/` → `assets/infrared/`). Never treat `Flipper-IRDB-main/` as the source of truth.
- Hash-skip sync only; no default deletes; do not flash Dev Board unless the user asks (`flash:devboard`).
- Respect pinned versions in `mise.toml` / `requirements.txt` / README.
- When `board_attached`, treat pins 10/12/13/14 as claimed by the backpack.

## Do not

- Commit `Flipper-IRDB-main/`, `.cache/`, `state/inventory.json`, or `state/*.local.json`.
- Delete `Flipper-IRDB-main/` unless the user asks.
- Copy IR remotes from the local zip dump into `assets/` — always remote-fetch.
- Drive motors from Flipper GPIO/rails; see [docs/shields.md](docs/shields.md).
- Invent pinouts; link official docs.

## Scope reminders

- Stock radios/IR stay in scope.
- Motor hardware: docs only until a build phase.
