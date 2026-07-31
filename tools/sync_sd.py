"""Bulk sync payload + curated infrared onto a mounted Flipper SD card (minimize overwrites)."""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ASSETS_INFRARED, PAYLOAD_EXT, repo_relative

SKIP_NAMES = {".gitkeep", ".gitignore", "README.md"}


def should_skip_file(path: Path) -> bool:
    if path.name in SKIP_NAMES:
        return True
    if path.name.endswith(".fap.json"):
        return True
    return False


def iter_source_files() -> list[tuple[Path, Path]]:
    """Return (local_file, relative_path_under_ext)."""
    mapping: list[tuple[Path, Path]] = []

    if ASSETS_INFRARED.is_dir():
        for path in sorted(ASSETS_INFRARED.rglob("*")):
            if not path.is_file() or should_skip_file(path):
                continue
            relative = Path("infrared") / path.relative_to(ASSETS_INFRARED)
            mapping.append((path, relative))

    if PAYLOAD_EXT.is_dir():
        for path in sorted(PAYLOAD_EXT.rglob("*")):
            if not path.is_file() or should_skip_file(path):
                continue
            relative = path.relative_to(PAYLOAD_EXT)
            if relative.as_posix().startswith("infrared/"):
                continue
            mapping.append((path, relative))

    return mapping


def sync_to_mount(mount_root: Path, dry_run: bool, force: bool) -> int:
    if not mount_root.exists():
        raise FileNotFoundError(f"Mount path does not exist: {mount_root}")

    copied = 0
    skipped = 0
    for source, relative in iter_source_files():
        destination = mount_root / relative
        if destination.is_file() and not force and filecmp.cmp(source, destination, shallow=False):
            print(f"SKIP {relative.as_posix()}")
            skipped += 1
            continue
        print(f"COPY {repo_relative(source)} -> {destination}")
        if not dry_run:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        copied += 1

    print(f"Done. copied={copied} skipped={skipped} dry_run={dry_run}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync curated payload onto mounted Flipper SD.")
    parser.add_argument(
        "mount",
        help="Mounted SD root (drive letter or path that contains infrared/, apps/, …).",
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overwrite even when bytes match.")
    arguments = parser.parse_args()

    try:
        return sync_to_mount(Path(arguments.mount), arguments.dry_run, arguments.force)
    except Exception as error:  # noqa: BLE001
        print(f"sync:sd failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
