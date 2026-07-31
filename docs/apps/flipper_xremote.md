# XRemote

**Catalog alias:** `flipper_xremote`  
**Category:** Infrared  
**Lab:** https://lab.flipper.net/apps/flipper_xremote

## What it does

Advanced infrared remote UI on top of stock **`.ir`** files under `/ext/infrared/` (IRDB picks, learned remotes). Better for multi-button / multi-remote workflows than stock Saved Remotes alone.

## Needs Wi-Fi Dev Board?

**No.** IR uses the Flipper’s built-in IR transceiver — GPIO backpack irrelevant.

## Pinout

None for remotes. Point the IR window at the target device.

## Related

- Curate remotes: `mise run irdb:search` / `irdb:fetch -- … --curate`
- Stock **Infrared** app still works for Learn / Universal / Saved Remotes
- Pin frequent `.ir` files via **Archive** (desktop → **Down** → Favorites)
