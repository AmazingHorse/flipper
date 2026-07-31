# Curated infrared remotes

Only remotes you actually use. Prefer:

```bash
mise run irdb:search -- "Brand Model"
mise run irdb:fetch -- TVs/Brand/File.ir --curate
```

Do **not** copy from a local `Flipper-IRDB-main/` zip dump for curation — fetch from upstream into `.cache/` then curate.

## Inventory

| Remote | Notes |
|--------|-------|
| `TVs/LG/LG_55LB870V_ZA.ir` | LG 55LB870V ZA / AKB73975729 (NEC). Upstream IRDB. **Partial** on owner TV — smoke-test sync target, not full coverage. |
