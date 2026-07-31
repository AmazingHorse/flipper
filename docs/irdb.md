# Flipper-IRDB (selective use)

Upstream catalog: [logickworkshop/Flipper-IRDB](https://github.com/logickworkshop/Flipper-IRDB).

Layout: `DeviceType / Brand / … / Model.ir`.

**Do not** git-submodule or commit the whole database. It is large; you rarely need all of it on disk or on the SD card.

## Day-to-day workflow

1. Find the brand/model path on GitHub (or in a local cache).
2. Grab **one folder or a few `.ir` files**.
3. Copy onto the Flipper SD card under `infrared/` (direct SD mount is faster/safer than QFlipper for many files).
4. Optionally keep remotes you actually use in-repo under `assets/infrared/` (curated, small, committed).

## Search upstream (on demand)

Find paths without browsing GitHub by hand:

```bash
mise run irdb:search -- "LG 55LB870"
mise run irdb:search -- LG_55LB870V_ZA --fetch          # curate first hit
mise run irdb:search -- "TVs/LG" --limit 20
```

Uses the GitHub Trees API against [logickworkshop/Flipper-IRDB](https://github.com/logickworkshop/Flipper-IRDB) (no full clone). `--local-only` searches `.cache/Flipper-IRDB` if you already sparse-fetched.

## On-demand sparse fetch (preferred)

```bash
mise run irdb:fetch -- TVs/LG/LG_55LB870V_ZA.ir --curate
```

This sparse-clones into `.cache/Flipper-IRDB` and copies into `assets/infrared/`. Do **not** curate by copying from a local `Flipper-IRDB-main/` zip dump.

Manual equivalent:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/logickworkshop/Flipper-IRDB.git .cache/Flipper-IRDB
cd .cache/Flipper-IRDB
git sparse-checkout set TVs/LG
```

`.cache/` is gitignored.

## Local zip extract

If `Flipper-IRDB-main/` exists in the repo root, it is a leftover zip extract—**gitignored** and user-managed. Prefer upstream + sparse `.cache/` instead; delete the zip tree yourself when finished with it. Agents must not delete it unless asked.

## SD install notes

- Prefer copying selected remotes only; full-IRDB dumps waste space and slow QFlipper transfers.
- Official install guidance lives in the upstream README (SD mount, QFlipper, mobile app).
