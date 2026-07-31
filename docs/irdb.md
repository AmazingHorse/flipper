# Flipper-IRDB (selective use)

Upstream catalog: [logickworkshop/Flipper-IRDB](https://github.com/logickworkshop/Flipper-IRDB).

Layout: `DeviceType / Brand / … / Model.ir`.

**Do not** git-submodule or commit the whole database. It is large; you rarely need all of it on disk or on the SD card.

## Day-to-day workflow

1. Find the brand/model path on GitHub (or in a local cache).
2. Grab **one folder or a few `.ir` files**.
3. Copy onto the Flipper SD card under `infrared/` (direct SD mount is faster/safer than QFlipper for many files).
4. Optionally keep remotes you actually use in-repo under `assets/infrared/` (curated, small, committed).

## On-demand sparse clone

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/logickworkshop/Flipper-IRDB.git .cache/Flipper-IRDB
cd .cache/Flipper-IRDB
git sparse-checkout set TVs/Samsung
```

Then copy chosen `.ir` files to `assets/infrared/` and/or the SD `infrared/` folder.

One-offs: download a single file from the GitHub UI, or fetch a raw URL.

`.cache/` is gitignored. A future `mise` task `irdb:fetch` may wrap this; not required yet.

## Local zip extract

If `Flipper-IRDB-main/` exists in the repo root, it is a leftover zip extract—**gitignored** and user-managed. Prefer upstream + sparse `.cache/` instead; delete the zip tree yourself when finished with it. Agents must not delete it unless asked.

## SD install notes

- Prefer copying selected remotes only; full-IRDB dumps waste space and slow QFlipper transfers.
- Official install guidance lives in the upstream README (SD mount, QFlipper, mobile app).
