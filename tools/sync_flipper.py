"""Hash-skip USB sync of payload/ext (and assets infrared) to Flipper /ext.

Uses the official FlipperStorage implementation from the uFBT SDK
(~/.ufbt/current/scripts), not a hand-rolled write_chunk loop.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    ASSETS_INFRARED,
    INVENTORY_PATH,
    PAYLOAD_EXT,
    load_json,
    repo_relative,
)

SKIP_NAMES = {".gitkeep", ".gitignore", "README.md"}


def import_flipper_storage():
    ufbt_scripts = Path.home() / ".ufbt" / "current" / "scripts"
    if not ufbt_scripts.is_dir():
        raise RuntimeError(
            "uFBT SDK scripts not found. Run: python -m ufbt update\n"
            f"Expected: {ufbt_scripts}"
        )
    scripts_path = str(ufbt_scripts)
    if scripts_path not in sys.path:
        sys.path.insert(0, scripts_path)
    from flipper.storage import FlipperStorage, FlipperStorageOperations

    return FlipperStorage, FlipperStorageOperations


def should_skip_file(path: Path) -> bool:
    if path.name in SKIP_NAMES:
        return True
    if path.name.endswith(".fap.json"):
        return True
    return False


def collect_sync_items(*, apps_only: bool, include_apps: bool) -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    if not apps_only and ASSETS_INFRARED.is_dir():
        for path in sorted(ASSETS_INFRARED.rglob("*")):
            if not path.is_file() or should_skip_file(path):
                continue
            relative = path.relative_to(ASSETS_INFRARED).as_posix()
            items.append((path, f"/ext/infrared/{relative}"))

    if PAYLOAD_EXT.is_dir():
        for path in sorted(PAYLOAD_EXT.rglob("*")):
            if not path.is_file() or should_skip_file(path):
                continue
            relative = path.relative_to(PAYLOAD_EXT).as_posix()
            if relative.startswith("infrared/"):
                continue
            is_app = relative.startswith("apps/") and path.suffix.lower() == ".fap"
            if apps_only and not is_app:
                continue
            if not include_apps and is_app:
                continue
            items.append((path, f"/ext/{relative}"))

    return items


def resolve_port(explicit_port: str | None) -> str:
    if explicit_port:
        return explicit_port
    inventory = load_json(INVENTORY_PATH)
    flipper = inventory.get("flipper") or {}
    port_name = flipper.get("port")
    if not port_name:
        raise RuntimeError("No Flipper port in inventory. Connect Flipper and run: mise run probe")
    if not flipper.get("reachable", True):
        print("Warning: last probe marked Flipper unreachable; trying anyway.", file=sys.stderr)
    return str(port_name)


def sync_files(
    port_name: str,
    *,
    force: bool,
    dry_run: bool,
    apps_only: bool,
    include_apps: bool,
) -> int:
    FlipperStorage, FlipperStorageOperations = import_flipper_storage()
    items = collect_sync_items(apps_only=apps_only, include_apps=include_apps)
    if not items:
        print("Nothing to sync.")
        return 0

    total_bytes = sum(path.stat().st_size for path, _ in items)
    print(
        f"Planning {len(items)} file(s), {total_bytes} bytes "
        f"(apps_only={apps_only}, include_apps={include_apps})"
    )
    if include_apps and total_bytes > 200_000:
        print(
            "Note: FAP USB transfers are slow. For big packs prefer: "
            "mise run sync:sd -- <SD_MOUNT>",
            file=sys.stderr,
        )

    if dry_run:
        for local_path, flipper_path in items:
            size = local_path.stat().st_size
            print(f"DRY {repo_relative(local_path)} ({size} B) -> {flipper_path}")
        return 0

    uploaded = 0
    skipped = 0
    failed = 0

    with FlipperStorage(port_name, chunk_size=8192) as storage:
        ops = FlipperStorageOperations(storage)
        for index, (local_path, flipper_path) in enumerate(items, start=1):
            size = local_path.stat().st_size
            print(
                f"[{index}/{len(items)}] {repo_relative(local_path)} "
                f"({size} B) -> {flipper_path}"
            )
            try:
                existed = storage.exist_file(flipper_path)
                if existed and not force:
                    local_hash = storage.hash_local(str(local_path))
                    remote_hash = storage.hash_flipper(flipper_path)
                    if local_hash == remote_hash:
                        print("  SKIP (md5 match)")
                        skipped += 1
                        continue
                print("  PUT …")
                ops.send_file_to_storage(flipper_path, str(local_path), force=force)
                uploaded += 1
                print("  OK")
            except Exception as error:  # noqa: BLE001
                failed += 1
                print(f"  FAIL: {error}", file=sys.stderr)

    print(f"Done. uploaded={uploaded} skipped={skipped} failed={failed}")
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="USB hash-skip sync to Flipper /ext (official FlipperStorage)."
    )
    parser.add_argument("--port", help="Override serial port from inventory.")
    parser.add_argument("--force", action="store_true", help="Upload even when MD5 matches.")
    parser.add_argument("--dry-run", action="store_true", help="List planned transfers only.")
    parser.add_argument(
        "--apps-only",
        action="store_true",
        help="Only sync payload/ext/apps/**/*.fap",
    )
    parser.add_argument(
        "--no-apps",
        action="store_true",
        help="Skip .fap files (IR and other small assets only).",
    )
    arguments = parser.parse_args()
    if arguments.apps_only and arguments.no_apps:
        print("Cannot combine --apps-only and --no-apps", file=sys.stderr)
        return 2

    try:
        port_name = resolve_port(arguments.port)
        return sync_files(
            port_name,
            force=arguments.force,
            dry_run=arguments.dry_run,
            apps_only=arguments.apps_only,
            include_apps=not arguments.no_apps,
        )
    except Exception as error:  # noqa: BLE001
        print(f"sync failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
