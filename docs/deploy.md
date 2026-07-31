# Deploy and inventory

## Daily loop

1. `mise install` once (pins Python **3.12.13**; creates `.venv`).
2. `mise run install` — install pinned deps from `requirements.txt`.
3. `mise run probe` — read-only USB scan → `state/inventory.json` (gitignored).
4. `mise run deploy` — probe + host templates + **USB hash-skip** Flipper SD sync. **Does not** touch the Wi-Fi Dev Board (no flash, no filesystem on the ESP32).

## Minimize writes

- USB sync compares local MD5 to Flipper MD5; identical files are skipped.
- No deletes on default sync (additive/update only).
- Host templates rewrite only when rendered bytes change.
- Prefer USB for small curated diffs; use `mise run sync:sd -- <mount>` for first load / large FAP packs.
- USB FAP uploads use the **official uFBT FlipperStorage** protocol (8 KiB chunks, timeouts, progress). The old hand-rolled CLI loop could hang — do not revive it.
- Useful flags: `python tools/sync_flipper.py --no-apps` (IR only), `--apps-only`, `--dry-run`.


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

## Lab apps

```bash
mise run apps:search -- uart
mise run apps:fetch          # curated list in payload/apps.toml → payload/ext/apps/
mise run deploy:flipper      # USB sync FAPs + IR (hash-skip)
```

Apps are matched to the Flipper API from `mise run probe` (your device: **87.1** on OFW 1.4.3).

## Host companions

PC tools are bootstrapped with mise — see [host.md](host.md):

```bash
mise run host:bootstrap   # openocd, avrdude, arm-none-eabi-gdb + pip
mise run deploy:host      # → host/generated/
```

