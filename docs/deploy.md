# Deploy and inventory

## Daily loop

1. `mise install` once (pins Python **3.12.13**; creates `.venv`).
2. `mise run install` — install pinned deps from `requirements.txt`.
3. `mise run probe` — read-only USB scan → `state/inventory.json` (gitignored).
4. `mise run deploy` — probe + host templates + **USB hash-skip** Flipper sync. **Does not** flash the Wi-Fi Dev Board.

## Minimize writes

- USB sync compares local MD5 to `storage md5` on device; identical files are skipped.
- No deletes on default sync (additive/update only).
- Host templates rewrite only when rendered bytes change.
- Prefer USB for small curated diffs; use `mise run sync:sd -- <mount>` for first load / large trees.

## IRDB fetch (remote, not the local zip)

Search upstream first:

```bash
mise run irdb:search -- "LG 55LB870"
mise run irdb:search -- LG_55LB870V_ZA --fetch
```

Then (or instead) sparse-fetch explicitly:

```bash
mise run irdb:fetch -- TVs/LG/LG_55LB870V_ZA.ir --curate
```

Sparse-clones into `.cache/Flipper-IRDB` (gitignored) from [logickworkshop/Flipper-IRDB](https://github.com/logickworkshop/Flipper-IRDB), then copies into `assets/infrared/`.

## Dev Board flash (explicit)

```bash
# Hold BOOT, connect USB, release BOOT
mise run flash:devboard
```

Default profile: official **Black Magic / CMSIS-DAP** via pinned `ufbt==0.2.6`.

## Manual local flags

Copy `state/devboard.local.example.json` → `state/devboard.local.json` and set `board_attached: true` when the backpack is on the Flipper header (claims pins 10/12/13/14).

## Smoke test remote

`assets/infrared/TVs/LG/LG_55LB870V_ZA.ir` — fetched from upstream; **partial** on owner TV. After first `deploy:flipper`, a second run should `SKIP` that path.
