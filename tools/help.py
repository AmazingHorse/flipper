#!/usr/bin/env python3
"""Print mise task cheat sheet for this repo."""

from __future__ import annotations

import subprocess
import sys


EXAMPLES = """
Common examples
---------------
  mise run help
  mise run install
  mise run probe
  mise run status
  mise run apps:fetch
  mise run apps:search -- uart
  mise run irdb:search -- "LG 55LB870"
  mise run irdb:fetch -- TVs/LG/LG_55LB870V_ZA.ir --curate
  mise run deploy                 # Flipper USB sync only (not Dev Board)
  mise run deploy:flipper-apps    # FAPs only over USB
  mise run sync:sd -- E:\\\\         # bulk copy to mounted SD root
  mise run flash:devboard         # Black Magic; hold BOOT first
  mise run host:bootstrap         # openocd + avrdude + arm gdb
  mise run host:check             # verify companion CLIs
  mise run deploy:host            # OpenOCD / GDB / companion snippets

Notes
-----
  - Pass script args after --  (e.g. mise run sync:sd -- E:\\\\)
  - sync_* / deploy never flash the Wi-Fi Dev Board
  - .fap binaries are gitignored; re-fetch with apps:fetch
  - Host companions: docs/host.md (this repo is not for dotfiles)
"""


def main() -> int:
    print("mise tasks", flush=True)
    print("==========", flush=True)
    completed = subprocess.run(
        ["mise", "tasks"],
        check=False,
    )
    print(EXAMPLES, flush=True)
    return completed.returncode


if __name__ == "__main__":
    sys.exit(main())
