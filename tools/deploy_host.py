"""Render host-side debug helpers from inventory; skip unchanged files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from string import Template

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    HOST_GENERATED,
    HOST_TEMPLATES,
    INVENTORY_PATH,
    load_json,
    repo_relative,
    write_text_if_changed,
)


def render_templates(inventory: dict) -> list[str]:
    HOST_GENERATED.mkdir(parents=True, exist_ok=True)
    flipper = inventory.get("flipper") or {}
    board = inventory.get("devboard") or {}
    host = inventory.get("host") or {}

    substitutions = {
        "probed_at": inventory.get("probed_at", "unknown"),
        "flipper_port": flipper.get("port") or "COMx",
        "flipper_firmware": (flipper.get("device_info") or {}).get("firmware_version") or "unknown",
        "devboard_cdc": ", ".join(board.get("cdc_ports") or []) or "none",
        "devboard_bootloader": ", ".join(board.get("bootloader_ports") or []) or "none",
        "board_attached": str(board.get("board_attached", False)),
        "devboard_mode": board.get("mode") or "blackmagic",
        "host_os": host.get("os") or "unknown",
        "blackmagic_gdb_default": "192.168.4.1:2345",
    }

    written: list[str] = []
    template_root = HOST_TEMPLATES
    if not template_root.is_dir():
        raise FileNotFoundError(f"Missing templates at {template_root}")

    for template_path in sorted(template_root.rglob("*")):
        if not template_path.is_file():
            continue
        relative = template_path.relative_to(template_root)
        target = HOST_GENERATED / relative
        # Strip .tmpl suffix when present
        if target.suffix == ".tmpl":
            target = target.with_suffix("")
        raw = template_path.read_text(encoding="utf-8")
        rendered = Template(raw).safe_substitute(substitutions)
        if write_text_if_changed(target, rendered):
            written.append(repo_relative(target))
            print(f"WRITE {repo_relative(target)}")
        else:
            print(f"SKIP  {repo_relative(target)}")

    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy host debug config from inventory.")
    parser.add_argument(
        "--require-inventory",
        action="store_true",
        help="Fail if inventory.json is missing.",
    )
    arguments = parser.parse_args()
    inventory = load_json(INVENTORY_PATH)
    if not inventory:
        if arguments.require_inventory:
            print("Missing inventory. Run: mise run probe", file=sys.stderr)
            return 1
        inventory = {
            "probed_at": "unprobed",
            "flipper": {},
            "devboard": {"board_attached": False, "mode": "blackmagic"},
            "host": {},
        }
        print("Warning: no inventory; rendering placeholders.", file=sys.stderr)

    try:
        render_templates(inventory)
    except Exception as error:  # noqa: BLE001
        print(f"deploy:host failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
