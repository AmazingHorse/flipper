# GPIO apps payload

Curated Lab FAPs land here via:

```bash
python tools/apps_fetch.py
# or
mise run apps:fetch
```

`.fap` binaries are **gitignored** (re-fetch anytime). Sidecar `*.fap.json` metadata can be committed.

**Guides (Wi-Fi board + pinout):** [docs/apps/README.md](../../../docs/apps/README.md)

Without the Wi-Fi Dev Board, prefer **DAP Link** + **SWD Probe** on these GPIO apps for ARM debug. When the backpack is attached later, pins 10/12/13/14 are claimed — see each app guide.
